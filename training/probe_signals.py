"""Paired §10.5 interventions with fixed retrieval, using temporary corpora only."""

from copy import deepcopy
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from app.config import get_settings
from app.ingestion.chunker import chunk_document
from app.ingestion.indexer import get_embedder, rebuild
from app.ingestion.loader import load_corpus
from app.retrieval.retriever import _load
from app.scoring.scorer import as_evidence, load_weights, score
from app.status.features import build_classifier_input
from app.temporal.scope import parse_scope

from training.export_classifier_data import VAL
from training.synth_corpora import corpus


def paired(rows: list[dict[str, Any]]) -> None:
    """Hold R, selection and edited passages fixed while varying E and conflicts."""
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        source = root / "base"
        questions = {q.id: q for q in corpus(source, VAL)}
        cfg = get_settings().model_copy(
            update={
                "CORPUS_DIR": str(source),
                "INDEX_DIR": str(root / "index"),
                "SQLITE_PATH": str(root / "metadata.db"),
            }
        )
        rebuild(cfg, get_embedder())
        engine = _load(cfg.index_path, cfg.database_path, 0)
        variants: dict[str, dict[str, str]] = {}
        try:
            for row in rows:
                q = questions[row["id"]]
                edit = {
                    "dispute": "equal",
                    "equal": "removed:" + q.group.rsplit("/", 1)[1],
                    "authority": "",
                }[q.scenario]
                if edit not in variants:
                    folder = root / f"variant-{len(variants)}"
                    corpus(folder, VAL, probe=edit)
                    variants[edit] = {
                        c.chunk_id: c.text
                        for meta, body in load_corpus(folder)
                        for c in chunk_document(meta, body)
                    }
                scope = parse_scope(q.question, date.fromisoformat(q.as_of))
                candidates = engine.retrieve(q.question, scope)
                kept, aside, old, _ = score(q.question, scope, deepcopy(candidates))
                for item in candidates:
                    item.chunk = item.chunk.model_copy(
                        update={"text": variants[edit][item.chunk.chunk_id]}
                    )
                _, _, conflicts, _ = score(q.question, scope, candidates)
                weights = load_weights()
                fresh = {i.chunk.chunk_id: as_evidence(i, weights) for i in candidates}
                for e in kept + aside:
                    update = fresh[e.chunk_id]
                    e.snippet = update.snippet
                    e.answer_span = update.answer_span
                row["frozen"] = build_classifier_input(
                    q.question, scope, kept, aside, old
                )
                for e in kept + aside:
                    e.scores = fresh[e.chunk_id].scores
                row["fresh"] = build_classifier_input(
                    q.question, scope, kept, aside, conflicts
                )
        finally:
            _load.cache_clear()
