"""Question answering from temporal scope through verification (§3)."""

from time import perf_counter

from app.conflict.nli import NLI
from app.features.answerability import QA
from app.generation.diagnostics import record, response_info
from app.generation.llm import LLM, MockLLM, get_llm
from app.generation.prompts import UNSUPPORTED, generate_answer
from app.retrieval.retriever import Retriever, get_retriever, timed
from app.schemas import (
    AnswerStatus,
    AskRequest,
    AskResponse,
    Evidence,
    TemporalScope,
    Trace,
    Verification,
)
from app.scoring.scorer import score
from app.status.classifier import Classifier
from app.status.decide import decide
from app.temporal.scope import content_query, parse_scope
from app.verification.verifier import repair_citations, verify


class ProviderUnavailable(RuntimeError):
    """The selected generation provider needs configuration."""


def answer_verified(
    question: str,
    scope: TemporalScope,
    status: AnswerStatus,
    evidence: list[Evidence],
    times: dict[str, float],
    llm: LLM | None = None,
    nli: NLI | None = None,
) -> tuple[str, Verification | None, str]:
    """§3 steps 8–9. Verify each attempt, including the final extractive fallback."""
    times["generate"] = times["verify"] = 0.0
    if status == AnswerStatus.UNSUPPORTED:
        return UNSUPPORTED, None, "none"
    start = perf_counter()
    if llm is None:
        try:
            llm = get_llm()
        except ValueError as exc:
            raise ProviderUnavailable("Generation provider is not configured") from exc
    model = getattr(
        llm, "model", "mock" if isinstance(llm, MockLLM) else type(llm).__name__
    )
    for attempt in range(3):
        fallback = attempt == 2
        response_info.set({})
        text = generate_answer(
            question,
            scope,
            status,
            evidence,
            MockLLM() if fallback else llm,
            strict=attempt == 1,
        )
        times["generate"] += (perf_counter() - start) * 1000
        start = perf_counter()
        result = verify(text, evidence, nli)
        text = repair_citations(text, result, len(evidence))
        times["verify"] += (perf_counter() - start) * 1000
        result.regenerated = attempt > 0
        if not fallback:
            if not text or (response_info.get() or {}).get("finish_reason") == "length":
                result.passed = False
            record(question, attempt, result)
        if fallback:
            result.passed = False
        if result.passed or fallback:
            return text, result, model
        start = perf_counter()
    raise AssertionError("unreachable")


def ask(
    request: AskRequest,
    *,
    classifier: Classifier | None = None,
    retriever: Retriever | None = None,
    qa: QA | None = None,
    nli: NLI | None = None,
    llm: LLM | None = None,
) -> AskResponse:
    """§3. Count unique first-stage hits before the rerank cutoff."""
    times: dict[str, float] = {}
    stages: dict[str, float] = {}
    q = request.question
    with timed(times, "scope"):
        scope = parse_scope(q, request.as_of)
        query = content_query(q, scope)
    with timed(times, "retrieve"):
        engine = retriever or get_retriever()
        rankings = engine.first_stage(query, stages)
        count = len(set(rankings[0]).union(rankings[1]))
        items = engine.rank(query, scope, rankings, "RRF + reranker", stages)
    times["rerank"] = stages["rerank"]
    times["retrieve"] -= times["rerank"]
    evidence, aside, conflicts, scored = score(
        q, scope, items, request.top_k, qa=qa, nli=nli
    )
    for stage in ("features", "conflicts", "scoring"):
        times["score" if stage == "scoring" else stage] = scored.get(stage, 0.0)
    with timed(times, "status"):
        decision, evidence, aside = decide(
            scope, evidence, aside, conflicts, question=q, classifier=classifier
        )
    text, verification, model = answer_verified(
        q, scope, decision.status, evidence, times, llm, nli
    )
    trace = (
        Trace(
            timings_ms=times,
            candidates_first_stage=count,
            set_aside_count=len(aside),
            llm_model=model,
        )
        if request.debug
        else None
    )
    return AskResponse(
        question=q,
        answer=text,
        status=decision.status,
        status_decision=decision,
        temporal_scope=scope,
        evidence=evidence,
        set_aside=aside,
        conflicts=conflicts,
        verification=verification,
        trace=trace,
    )
