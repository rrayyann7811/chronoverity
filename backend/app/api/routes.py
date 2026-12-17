from datetime import date

from fastapi import APIRouter, Request

from app.api.debug import router as debug_router
from app.api.documents import router as documents_router
from app.config import get_settings
from app.ingestion.indexer import index_ready
from app.schemas import (
    AnswerStatus,
    AskRequest,
    AskResponse,
    Claim,
    Conflict,
    Evidence,
    ScoreBreakdown,
    StatusDecision,
    TemporalScope,
    Trace,
    Verification,
)

router = APIRouter()
router.include_router(documents_router)
router.include_router(debug_router)


@router.get("/health")
def health(request: Request) -> dict[str, str | bool]:
    settings = get_settings()
    return {
        "status": "ok",
        "version": request.app.version,
        "llm_provider": settings.LLM_PROVIDER,
        "status_mode": settings.STATUS_MODE,
        "api_key_configured": bool(settings.OPENAI_COMPAT_API_KEY.strip()),
        "index_ready": index_ready(settings),
    }


@router.post("/ask")
def ask(request: AskRequest) -> AskResponse:
    """Return a fixed attendance example for M0, regardless of the question."""
    current = Evidence(
        id=1,
        doc_id="attendance-policy-v2",
        chunk_id="attendance-policy-v2#1",
        title="Minimum Attendance Policy (Revised)",
        issuer="Academic Council",
        source_type="official_policy",
        authority=0.9,
        published_date=date(2023, 6, 15),
        valid_from=date(2023, 7, 1),
        valid_to=None,
        validity_state="valid",
        snippet="Students must attend at least 80% of classes in each course.",
        answer_span="80%",
        scores=ScoreBreakdown(R=0.98, T=1, A=0.9, E=0.96, C=0, S=0.967),
    )
    handbook = Evidence(
        id=2,
        doc_id="student-handbook",
        chunk_id="student-handbook#3",
        title="Student Handbook",
        issuer="Academic Office",
        source_type="official_policy",
        authority=0.9,
        published_date=date(2024, 6, 1),
        valid_from=date(2024, 7, 1),
        valid_to=None,
        validity_state="valid",
        snippet="The minimum attendance per course is 80%.",
        answer_span="80%",
        scores=ScoreBreakdown(R=0.9, T=1, A=0.9, E=0.92, C=0, S=0.925),
    )
    previous = Evidence(
        id=0,
        doc_id="attendance-policy-v1",
        chunk_id="attendance-policy-v1#1",
        title="Minimum Attendance Policy",
        issuer="Academic Council",
        source_type="official_policy",
        authority=0.9,
        published_date=date(2019, 6, 15),
        valid_from=date(2019, 7, 1),
        valid_to=date(2023, 6, 30),
        validity_state="expired",
        set_aside_reason="superseded",
        snippet="The minimum attendance per course is 75%.",
        answer_span="75%",
        scores=ScoreBreakdown(R=0.94, T=0.03, A=0.9, E=0.96, C=0, S=0.757),
    )
    return AskResponse(
        question=request.question,
        answer="Students must attend at least 80% of classes in each course [1][2].",
        status=AnswerStatus.CURRENT,
        status_decision=StatusDecision(
            status=AnswerStatus.CURRENT,
            confidence=0.98,
            source="rules",
            rule_status=AnswerStatus.CURRENT,
            reasons=["The revised policy supersedes the 75% requirement."],
        ),
        temporal_scope=TemporalScope(
            kind="implicit_now", reference_date=date(2026, 12, 15)
        ),
        evidence=[current, handbook],
        set_aside=[previous],
        conflicts=[
            Conflict(
                chunk_a=current.chunk_id,
                chunk_b=previous.chunk_id,
                sentence_a=current.snippet,
                sentence_b=previous.snippet,
                contradiction_prob=0.99,
                resolved=True,
                resolution="supersedes",
                winner=current.chunk_id,
            )
        ],
        verification=Verification(
            claims=[
                Claim(
                    text=current.snippet, supported=True, entailment=0.99, evidence_id=1
                )
            ],
            support_rate=1,
            passed=True,
            regenerated=False,
        ),
        trace=Trace(
            timings_ms={"retrieval": 12.5, "generation": 30, "verification": 9},
            candidates_first_stage=3,
            set_aside_count=1,
            llm_model="mock",
        ),
    )
