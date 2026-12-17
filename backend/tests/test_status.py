from datetime import date
from pathlib import Path

import pytest

from app.config import get_settings
from app.schemas import AnswerStatus as Status
from app.schemas import (
    Conflict,
    Evidence,
    ScoreBreakdown,
    TemporalScope,
)
from app.status.decide import decide
from app.status.rules import apply_status

TODAY = date(2026, 12, 15)
NOW = TemporalScope(kind="implicit_now", reference_date=TODAY)
PAST = TemporalScope(
    kind="explicit_range",
    reference_date=date(2021, 12, 31),
    start=date(2021, 1, 1),
    end=date(2021, 12, 31),
)
PAIR = Conflict(
    chunk_a="1",
    chunk_b="2",
    sentence_a="A",
    sentence_b="B",
    contradiction_prob=0.99,
    resolved=False,
)


def source(
    i: int = 1, r: float = 1, e: float = 1, expired: int | None = None
) -> Evidence:
    return Evidence(
        id=0 if expired else i,
        doc_id=str(i),
        chunk_id=str(i),
        title="Fees",
        issuer=f"Office {i}",
        source_type="official_policy",
        authority=0.9,
        published_date=date(2019, 1, 1),
        valid_from=date(2019, 1, 1),
        valid_to=date(expired, 6, 30) if expired else None,
        validity_state="expired" if expired else "valid",
        set_aside_reason="expired" if expired else None,
        snippet=f"# Fees\n1. Apply early. The fee is ₹{i}00.",
        answer_span=f"₹{i}00",
        scores=ScoreBreakdown(R=r, T=1, A=0.9, E=e, C=0, S=0.8),
    )


@pytest.mark.parametrize(
    "scope,items,conflicts,expected",
    [
        (NOW, [source()], [], Status.CURRENT),
        (NOW, [source(r=0), source(2, r=0)], [PAIR], Status.UNSUPPORTED),
        (NOW, [], [], Status.UNSUPPORTED),
        (PAST, [source(e=0)], [], Status.INSUFFICIENT),
        (PAST, [source()], [], Status.PERIOD_SPECIFIC),
        (PAST, [source(e=0), source(2, e=0)], [PAIR], Status.CONTESTED),
        (NOW, [source()], [PAIR], Status.CURRENT),
        (
            NOW,
            [source(), source(2)],
            [PAIR.model_copy(update={"resolved": True})],
            Status.CURRENT,
        ),
        (
            TemporalScope(kind="explicit_point", reference_date=TODAY),
            [source()],
            [],
            Status.CURRENT,
        ),
        (
            TemporalScope(kind="explicit_point", reference_date=date(2027, 1, 1)),
            [source()],
            [],
            Status.PERIOD_SPECIFIC,
        ),
        (
            NOW,
            [source().model_copy(update={"valid_to": date(2027, 1, 1)})],
            [],
            Status.PERIOD_SPECIFIC,
        ),
    ],
)
def test_order(
    scope: TemporalScope,
    items: list[Evidence],
    conflicts: list[Conflict],
    expected: Status,
) -> None:
    decision, _, _ = apply_status(scope, items, [], conflicts, today=TODAY)
    assert decision.rule_status == decision.status == expected and decision.reasons


def test_expired_promotion() -> None:
    old = [source(i, expired=2020 + i) for i in (2, 1, 3)] + [
        source(4, r=0, expired=2025),
        source(5, e=0, expired=2026),
    ]
    decision, items, left = apply_status(NOW, [source(r=0)], old, [])
    assert decision.status == Status.OUTDATED and decision.reasons
    assert [(e.id, e.doc_id) for e in items] == [(1, "3"), (2, "2")]
    assert all(e.validity_state == "expired" and not e.set_aside_reason for e in items)
    assert left == [old[1], *old[3:]] and old[0].id == 0
    assert apply_status(PAST, [], old, [])[0].status == Status.INSUFFICIENT
    assert apply_status(NOW, [source()], old, [])[0].status == Status.CURRENT


@pytest.mark.parametrize("mode", ["classifier", "hybrid", "rules"])
def test_dispatch(mode: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(get_settings(), "STATUS_MODE", mode)
    monkeypatch.setattr(get_settings(), "STATUS_CLASSIFIER_PATH", str(tmp_path))
    result = decide(NOW, [source()], [], [])[0]
    assert result.source == "rules" and result.status == Status.CURRENT
    assert ("classifier not available" in result.reasons) == (mode != "rules")
