from datetime import date
from math import exp

import pytest

from app.db.models import Chunk, Document
from app.features.temporal_score import temporal_score
from app.retrieval.candidate import Candidate
from app.temporal.scope import parse_scope
from app.temporal.validity import partition


def candidate(
    key: str, start: date | None, end: date | None = None, prev: str | None = None
) -> Candidate:
    doc = Document(
        doc_id=key,
        valid_from=start,
        valid_to=end,
        published_date=date(2022, 1, 1),
        supersedes=prev,
    )
    return Candidate(Chunk(chunk_id=key + "#1", doc_id=key), doc)


def test_states_and_scores() -> None:
    scope = parse_scope("", date(2023, 1, 1))
    current = candidate("a", date(2023, 1, 1))
    expired = candidate("b", date(2019, 1, 1), date(2022, 12, 31))
    future = candidate("c", date(2023, 1, 3))
    unknown = candidate("d", None)
    items = [current, expired, future, unknown]
    assert partition(items, scope) == ([current, unknown], [expired, future])
    assert [i.validity_state for i in items] == [
        "valid",
        "expired",
        "future",
        "unknown",
    ]
    assert [i.set_aside_reason for i in items] == [None, "expired", "future", None]
    assert [temporal_score(i.document, scope, 365) for i in items] == pytest.approx(
        [1, exp(-1 / 365), exp(-2 / 365), exp(-1)]
    )


def test_range_and_supersession() -> None:
    old = candidate("old", date(2019, 1, 1), date(2023, 6, 30))
    new = candidate("new", date(2023, 7, 1), prev="old")
    items = [old, new]
    assert partition(items, parse_scope("in 2023")) == (items, [])
    assert partition(items, parse_scope("30 June 2023")) == ([old], [new])
    assert new.set_aside_reason == "future"
    assert partition(items, parse_scope("1 July 2023")) == ([new], [old])
    assert old.set_aside_reason == "expired"
    old.document.valid_to = None
    for text in ["1 July 2023", "in 2024"]:
        assert partition(items, parse_scope(text)) == ([new], [old])
        assert old.set_aside_reason == "superseded" and old.validity_state == "valid"
    assert partition(items, parse_scope("in 2023")) == (items, [])
    new.document.valid_to = date(2024, 6, 30)
    assert partition(items, parse_scope("in 2024")) == (items, [])


def test_range_gap() -> None:
    scope = parse_scope("in 2023")
    for item in [
        candidate("a", date(2021, 1, 1), date(2022, 12, 31)),
        candidate("b", date(2024, 1, 1)),
    ]:
        assert temporal_score(item.document, scope, 10) == pytest.approx(exp(-0.1))
