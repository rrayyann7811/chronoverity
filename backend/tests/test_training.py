from collections import Counter
from datetime import date

import pytest
from training.fit_weights import fit_weights, mrr
from training.generate_synthetic import examples

from app.schemas import AnswerStatus as Status
from app.status import features
from app.status.rules import apply_status
from tests.test_status import PAST, source


@pytest.fixture(autouse=True)
def fake_tokens(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(features, "token_count", lambda text: 2 * len(text.split()) + 2)


def test_synthetic() -> None:
    counts: Counter[tuple[str, Status]] = Counter()
    owners = {}
    for (split, ex), repeat in zip(examples(42), examples(42), strict=True):
        assert (split, ex) == repeat
        counts[split, ex.label] += 1
        assert owners.setdefault(ex.group.key, split) == split
        items = ex.kept + ex.aside
        for item in items:
            entity = item.doc_id.split("-")[0]
            assert owners.setdefault(entity + "/" + item.title, split) == split
            assert (item.validity_state == "valid") == (
                item.valid_from <= ex.scope.reference_date
                and (not item.valid_to or ex.scope.reference_date <= item.valid_to)
            )
        text = ex.text()
        assert len(text.split()) < 380
        assert all(x not in text for x in ["R=", "E=", "C=", *Status])
        assert (
            apply_status(
                ex.scope, ex.kept, ex.aside, ex.conflicts, today=date(2026, 12, 17)
            )[0].status
            == ex.label
        )
        relevant = [e for e in ex.kept if e.title == ex.group.topic]
        expired = [
            e
            for e in ex.aside
            if e.title == ex.group.topic and e.validity_state == "expired"
        ]
        if ex.label == Status.OUTDATED:
            assert (
                ex.scope.kind == "implicit_now"
                and not relevant
                and expired[0].answer_span in expired[0].snippet
            )
        elif ex.label == Status.CONTESTED:
            a, b = relevant
            assert (
                a.issuer != b.issuer
                and a.authority == b.authority
                and a.answer_span != b.answer_span
            )
            assert all(e.answer_span in e.snippet for e in relevant)
        elif ex.label == Status.UNSUPPORTED:
            assert items and not any(e.title == ex.group.topic for e in items)
        elif ex.label == Status.INSUFFICIENT:
            assert relevant and not any(e.answer_span for e in relevant)
        else:
            assert relevant[0].answer_span in relevant[0].snippet
            assert bool(relevant[0].valid_to) == (ex.label == Status.PERIOD_SPECIFIC)
    assert len(owners) == 1000
    assert counts == {
        (s, label): n
        for label in Status
        for s, n in [("train", 800), ("val", 100), ("test", 100)]
    }


def test_metadata_budget() -> None:
    kept = [source(i) for i in range(1, 6)]
    aside = [source(i, expired=2020) for i in range(6, 9)]
    for e in kept + aside:
        e.snippet = "Context. " * 80 + f"The amount is {e.answer_span}."
    text = features.build_classifier_input("Fee?", PAST, kept, aside, [])
    assert len(text.split()) < 380 and features.token_count(text) <= 512
    assert "explicit_range range=2021-01-01..2021-12-31 reference=2021-12-31" in text
    assert text.count("state=valid") == 4 and text.count("state=expired") == 2
    assert text.count("source=official_policy A=0.90 valid=2019-01-01..") == 6
    assert text.count("2020-06-30") == 2 and text.count("The amount is") == 6


def test_fit() -> None:
    rows = [([source(1, r=1, e=0), source(2, r=0, e=1)], {"2"})]
    chosen, top = fit_weights(rows)
    assert len(top) == 10 and mrr(rows, chosen) == 1
    assert chosen["delta"] > chosen["alpha"]
    assert chosen["lambda"] == 0.3
    assert mrr([([], {"missing"})], chosen) == 0
