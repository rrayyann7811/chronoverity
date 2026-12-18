"""Resumable pre-decision inference on isolated fictional indexes (§10.1)."""

import hashlib
import json
import logging
import sqlite3
import tempfile
import zlib
from contextlib import closing
from dataclasses import asdict
from datetime import date
from pathlib import Path

from app.config import ROOT, get_settings
from app.device import resolve_device
from app.ingestion.indexer import get_embedder, rebuild
from app.retrieval.retriever import Retriever, _load
from app.scoring.scorer import score
from app.temporal.scope import parse_scope

from training.export_classifier_data import CORPORA, OUT, VAL, write_data
from training.synth_corpora import ORGS, Question, corpus

LOG = logging.getLogger(__name__)


def infer(engine: Retriever, q: Question) -> bytes:
    """§3 steps 1–6. Batch candidate texts through the production model wrappers."""
    scope = parse_scope(q.question, date.fromisoformat(q.as_of))
    items = engine.retrieve(q.question, scope)
    kept, aside, conflicts, _ = score(q.question, scope, items)
    data = [
        scope.model_dump(mode="json"),
        *[
            [e.model_dump(mode="json") for e in group]
            for group in (kept, aside, conflicts)
        ],
    ]
    return zlib.compress(json.dumps(data, ensure_ascii=False).encode(), 1)


def fingerprint(directory: Path) -> str:
    """Invalidate cached candidates if corpus, settings or retrieval code changes."""
    digest = hashlib.sha256()
    cfg = get_settings()
    for key, value in sorted(cfg.model_dump().items()):
        if key.startswith(
            (
                "DEVICE",
                "TOP_K",
                "QA_",
                "NLI_",
                "EMBEDDING_",
                "RERANKER_",
                "TAU_",
                "SIM_",
                "AUTHORITY_",
                "THETA_",
            )
        ):
            digest.update(f"{key}={value}".encode())
    app = ROOT / "backend/app"
    files = list(directory.glob("*.md")) + [
        ROOT / cfg.WEIGHTS_PATH,
        app / "scoring/calibration.json",
        app / "text.py",
    ]
    for part in (
        "retrieval",
        "temporal",
        "conflict",
        "features",
        "scoring",
        "ingestion",
    ):
        files.extend((app / part).glob("*.py"))
    for path in sorted(files):
        digest.update(path.read_bytes())
    return digest.hexdigest()


def run_index(
    db: sqlite3.Connection, directory: Path, questions: list[Question], name: str
) -> dict[str, str]:
    version = fingerprint(directory)
    keys = {
        q.id: hashlib.sha256((version + json.dumps(asdict(q))).encode()).hexdigest()
        for q in questions
    }
    known = {r[0] for r in db.execute("SELECT key FROM pipeline")}
    pending = [q for q in questions if keys[q.id] not in known]
    LOG.info(
        "%s: %d cached, %d pending", name, len(questions) - len(pending), len(pending)
    )
    if not pending:
        return keys
    cfg = get_settings()
    if resolve_device(cfg.DEVICE) != "mps" or not cfg.RERANKER_ENABLED:
        raise RuntimeError("Generation requires MPS and the configured reranker")
    with tempfile.TemporaryDirectory(prefix=f"chronoverity-{name}-") as folder:
        settings = cfg.model_copy(
            update={
                "CORPUS_DIR": str(directory),
                "INDEX_DIR": folder,
                "SQLITE_PATH": str(Path(folder) / "metadata.db"),
            }
        )
        LOG.info("%s %s", name, rebuild(settings, get_embedder()))
        engine = _load(settings.index_path, settings.database_path, 0)
        for i, q in enumerate(pending, 1):
            payload = infer(engine, q)
            with db:
                db.execute(
                    "INSERT OR REPLACE INTO pipeline VALUES (?,?)",
                    (keys[q.id], payload),
                )
            if i % 50 == 0 or i == len(pending) or i == 1:
                LOG.info("%s %d/%d", name, i, len(pending))
        _load.cache_clear()
    return keys


def build(db: sqlite3.Connection) -> None:
    db.execute(
        "CREATE TABLE IF NOT EXISTS pipeline(key TEXT PRIMARY KEY,payload BLOB NOT NULL)"
    )
    groups = {}
    for org in ORGS:
        directory = CORPORA / org
        qs = corpus(directory, org)
        keys = run_index(db, directory, qs, org)
        groups[org] = (qs, keys)
    qs, _ = groups[VAL]
    probe_keys: dict[str, dict[str, str]] = {"dispute": {}, "equal": {}}
    # Leave other facts unchanged when removing the answer for a CURRENT question.
    edits: dict[str, list[Question]] = {}
    for q in qs:
        if q.scenario == "dispute":
            edits.setdefault("equal", []).append(q)
        elif q.scenario == "equal":
            attr = q.group.rsplit("/", 1)[1]
            edits.setdefault(f"removed:{attr}", []).append(q)
    for edit, subset in edits.items():
        with tempfile.TemporaryDirectory() as tmp:
            corpus(Path(tmp), VAL, probe=edit)
            probe_keys[subset[0].scenario].update(
                run_index(db, Path(tmp), subset, edit)
            )
    write_data(db, groups, probe_keys)


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    OUT.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(OUT / "cache.sqlite")) as db:
        build(db)


if __name__ == "__main__":
    main()
