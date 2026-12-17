"""Compute evidence features and ranking (§§8.1–8.5)."""

import json
from pathlib import Path

from app.config import ROOT, get_settings
from app.conflict.detector import detect
from app.conflict.nli import NLI
from app.features.answer_type import expected_type, matches
from app.features.answerability import QA, get_qa
from app.features.authority import authority
from app.retrieval.candidate import Candidate
from app.retrieval.retriever import timed
from app.schemas import Conflict, Evidence, ScoreBreakdown, TemporalScope
from app.scoring.calibration import load_fit
from app.temporal.scope import content_query
from app.text import model_text

DEFAULTS = {"alpha": 0.4, "beta": 0.2, "gamma": 0.15, "delta": 0.25, "lambda": 0.3}


def load_weights(path: Path | None = None) -> dict[str, float]:
    path = path or ROOT / get_settings().WEIGHTS_PATH
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(DEFAULTS, indent=2) + "\n")
    return json.loads(path.read_text())


def preliminary(item: Candidate, w: dict[str, float]) -> float:
    """§8.1. Preliminary score = αR + βT + γA + δE."""
    return (
        w["alpha"] * item.R
        + w["beta"] * item.T
        + w["gamma"] * item.A
        + w["delta"] * item.E
    )


def breakdown(item: Candidate, w: dict[str, float]) -> ScoreBreakdown:
    """§8.1. S = αR + βT + γA + δE − λC."""
    return ScoreBreakdown(
        R=item.R,
        T=item.T,
        A=item.A,
        E=item.E,
        C=item.C,
        S=preliminary(item, w) - w["lambda"] * item.C,
    )


def features(
    query: str, items: list[Candidate], weights: dict[str, float], qa: QA
) -> None:
    """§§8.3–8.5. Include expired evidence for later OUTDATED decisions."""
    answers = qa.answer(query, [model_text(i.chunk) for i in items])
    fit = load_fit("E", get_settings().QA_MODEL)
    kind = expected_type(query)
    for item, answer in zip(items, answers, strict=True):
        item.A = authority(item.document.source_type, item.document.authority)
        item.qa_margin = answer.margin
        item.E = (
            fit.predict(answer.margin)
            if fit and answer.margin is not None
            else answer.E
        )
        item.answerability_reason = None
        if not matches(kind, answer.answer_span):
            item.E = 0
            item.answerability_reason = "answer type mismatch"
        item.answer_span = answer.answer_span
        item.answer_sentence = answer.answer_sentence
        item.preliminary = preliminary(item, weights)


def as_evidence(item: Candidate, w: dict[str, float]) -> Evidence:
    doc = item.document
    return Evidence(
        id=0,
        doc_id=doc.doc_id,
        chunk_id=item.chunk.chunk_id,
        title=doc.title,
        issuer=doc.issuer,
        source_type=doc.source_type,
        authority=item.A,
        published_date=doc.published_date,
        valid_from=doc.valid_from,
        valid_to=doc.valid_to,
        validity_state=item.validity_state,
        set_aside_reason=item.set_aside_reason,
        snippet=item.chunk.text,
        answer_span=item.answer_span,
        scores=breakdown(item, w),
    )


def score(
    question: str,
    scope: TemporalScope,
    candidates: list[Candidate],
    top_k: int = 6,
    *,
    qa: QA | None = None,
    nli: NLI | None = None,
) -> tuple[list[Evidence], list[Evidence], list[Conflict], dict[str, float]]:
    """§3 steps 5–6. Score partitioned retrieval output and number selected citations."""
    settings = get_settings()
    timings: dict[str, float] = {}
    if not candidates:
        return [], [], [], timings
    weights = load_weights()
    with timed(timings, "features"):
        features(content_query(question, scope), candidates, weights, qa or get_qa())
    with timed(timings, "conflicts"):
        conflicts = detect(
            candidates, settings.THETA_CONTRA, settings.AUTHORITY_MARGIN, nli
        )
    with timed(timings, "scoring"):
        entries = [as_evidence(i, weights) for i in candidates]
        entries.sort(key=lambda e: -e.scores.S)
        evidence = [e for e in entries if not e.set_aside_reason][:top_k]
        aside = [e for e in entries if e.set_aside_reason]
        for idx, entry in enumerate(evidence, 1):
            entry.id = idx
    return evidence, aside, conflicts, timings
