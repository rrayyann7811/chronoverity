from datetime import date
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class AnswerStatus(str, Enum):
    CURRENT = "CURRENT"
    OUTDATED = "OUTDATED"
    PERIOD_SPECIFIC = "PERIOD_SPECIFIC"
    CONTESTED = "CONTESTED"
    INSUFFICIENT = "INSUFFICIENT"
    UNSUPPORTED = "UNSUPPORTED"


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)  # 1..500 chars
    as_of: date | None = None
    top_k: int = Field(default=6, ge=1, le=10)  # 1..10
    debug: bool = True


class TemporalScope(BaseModel):
    kind: Literal["implicit_now", "explicit_point", "explicit_range"]
    reference_date: date
    start: date | None = None
    end: date | None = None
    matched_text: str | None = None


class ScoreBreakdown(BaseModel):
    R: float
    T: float
    A: float
    E: float
    C: float
    S: float


class Evidence(BaseModel):
    id: int  # 1-based citation number (0 for set-aside items)
    doc_id: str
    chunk_id: str
    title: str
    issuer: str
    source_type: str
    authority: float
    published_date: date
    valid_from: date | None
    valid_to: date | None
    validity_state: Literal["valid", "expired", "future", "unknown"]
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
    snippet: str
    answer_span: str | None = None
    scores: ScoreBreakdown


class Conflict(BaseModel):
    chunk_a: str
    chunk_b: str
    sentence_a: str
    sentence_b: str
    contradiction_prob: float
    resolved: bool
    resolution: Literal["supersedes", "authority", "same_issuer_recency"] | None = None
    winner: str | None = None  # chunk_id


class Claim(BaseModel):
    kind: Literal["factual", "meta"]
    text: str
    supported: bool
    entailment: float
    evidence_id: int | None
    citation_repaired: bool = False


class Verification(BaseModel):
    claims: list[Claim]
    support_rate: float
    passed: bool
    regenerated: bool


class StatusDecision(BaseModel):
    status: AnswerStatus
    confidence: float
    source: Literal["rules", "classifier", "hybrid"]
    rule_status: AnswerStatus
    classifier_status: AnswerStatus | None = None
    classifier_probs: dict[str, float] | None = None
    reasons: list[str]


class Trace(BaseModel):
    timings_ms: dict[str, float]
    candidates_first_stage: int
    set_aside_count: int
    llm_model: str


class AskResponse(BaseModel):
    question: str
    answer: str
    status: AnswerStatus
    status_decision: StatusDecision
    temporal_scope: TemporalScope
    evidence: list[Evidence]
    set_aside: list[Evidence]
    conflicts: list[Conflict]
    verification: Verification | None
    trace: Trace | None = Field(default=None, exclude_if=lambda value: value is None)


class DocumentSummary(BaseModel):
    doc_id: str
    title: str
    topic: str
    version: int | None
    issuer: str
    source_type: str
    authority: float
    published_date: date
    valid_from: date | None
    valid_to: date | None
    supersedes: str | None
    superseded_by: str | None


class DocumentDetail(DocumentSummary):
    content: str


class RankingWeights(BaseModel):
    alpha: float
    beta: float
    gamma: float
    delta: float
    lambda_: float = Field(alias="lambda")


class Thresholds(BaseModel):
    TAU_REL: float
    TAU_ANS: float
    THETA_CONTRA: float
    SIM_MIN: float
    CLASSIFIER_MIN_CONFIDENCE: float


class Models(BaseModel):
    embedding: str
    reranker: str
    nli: str
    qa: str
    classifier: str


class Meta(BaseModel):
    version: str
    status_mode: Literal["rules", "classifier", "hybrid"]
    classifier_loaded: bool
    llm_provider: Literal["ollama", "openai_compatible", "mock"]
    llm_model: str
    weights: RankingWeights
    thresholds: Thresholds
    models: Models
