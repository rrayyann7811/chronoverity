"""Internal retrieval state, prior to evidence selection."""

from dataclasses import dataclass
from typing import Literal

from app.db.models import Chunk, Document


@dataclass
class Candidate:
    chunk: Chunk
    document: Document
    bm25_rank: int | None = None
    dense_rank: int | None = None
    rrf_score: float = 0
    R: float = 0
    validity_state: Literal["valid", "expired", "future", "unknown"] = "unknown"
    set_aside_reason: (
        Literal[
            "expired",
            "future",
            "superseded",
            "overridden_by_authority",
            "overridden_by_recency",
        ]
        | None
    ) = None
    T: float = 0
    A: float = 0
    E: float = 0
    C: float = 0
    preliminary: float = 0
    answer_span: str | None = None
    answer_sentence: str | None = None
    dense_cosine: float = 0
    reranker_logit: float = 0
    qa_margin: float | None = None
    answerability_reason: str | None = None
