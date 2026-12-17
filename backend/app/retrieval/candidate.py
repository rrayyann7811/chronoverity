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
    set_aside_reason: Literal["expired", "future", "superseded"] | None = None
    T: float = 0
