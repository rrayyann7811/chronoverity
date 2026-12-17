"""Ordered status rules and citation selection (§8.6)."""

from datetime import date

from app.config import get_settings
from app.schemas import AnswerStatus as Status
from app.schemas import (
    Conflict,
    Evidence,
    StatusDecision,
    TemporalScope,
)

Result = tuple[StatusDecision, list[Evidence], list[Evidence]]


def apply_status(
    scope: TemporalScope,
    evidence: list[Evidence],
    set_aside: list[Evidence],
    conflicts: list[Conflict],
    *,
    today: date | None = None,
) -> Result:
    """§8.6. First match wins. Only expired citations need renumbering."""
    cfg = get_settings()

    def decide(status: Status, reason: str) -> Result:
        return (
            StatusDecision(
                status=status,
                rule_status=status,
                source="rules",
                confidence=1.0,
                reasons=[reason],
            ),
            evidence,
            set_aside,
        )

    def answers(e: Evidence) -> bool:
        return e.scores.R >= cfg.TAU_REL and e.scores.E >= cfg.TAU_ANS

    if not any(e.scores.R >= cfg.TAU_REL for e in evidence + set_aside):
        return decide(
            Status.UNSUPPORTED, "No retrieved document meets the relevance threshold."
        )
    if (
        scope.kind == "implicit_now"
        and not any(map(answers, evidence))
        and any(e.validity_state == "expired" and answers(e) for e in set_aside)
    ):
        evidence, set_aside = expired_sources(set_aside)
        return decide(
            Status.OUTDATED,
            "Only expired evidence answers the question. The latest policy ended on "
            + str(evidence[0].valid_to)
            + ".",
        )
    ids = {e.chunk_id for e in evidence}
    if any(not c.resolved and {c.chunk_a, c.chunk_b} <= ids for c in conflicts):
        return decide(
            Status.CONTESTED,
            "Selected sources disagree and no resolution rule applies.",
        )
    if not any(e.scores.E >= cfg.TAU_ANS for e in evidence):
        return decide(
            Status.INSUFFICIENT,
            "Relevant documents exist but the selected passages lack a sufficient answer.",
        )
    now = today or date.today()
    if scope.kind != "implicit_now" and not (
        (scope.start or date.min) <= now <= (scope.end or date.max)
        if scope.kind == "explicit_range"
        else scope.reference_date == now
    ):
        return decide(Status.PERIOD_SPECIFIC, "The requested period excludes today.")
    if evidence[0].valid_to:
        return decide(
            Status.PERIOD_SPECIFIC,
            f"The leading policy ends on {evidence[0].valid_to}.",
        )
    return decide(
        Status.CURRENT,
        "The selected evidence supports an answer at the reference date without an unresolved conflict.",
    )


def expired_sources(set_aside: list[Evidence]) -> tuple[list[Evidence], list[Evidence]]:
    """§8.6. Promote at most two relevant answer-bearing expired sources."""
    cfg = get_settings()
    expired = sorted(
        (
            e
            for e in set_aside
            if e.validity_state == "expired"
            and e.scores.R >= cfg.TAU_REL
            and e.scores.E >= cfg.TAU_ANS
        ),
        key=lambda e: e.valid_to or date.min,
        reverse=True,
    )[:2]
    return [
        e.model_copy(update={"id": i, "set_aside_reason": None})
        for i, e in enumerate(expired, 1)
    ], [e for e in set_aside if e not in expired]
