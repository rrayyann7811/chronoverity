from datetime import date
from pathlib import Path

import pytest

from app.conflict.detector import detect, eligible_pairs, normalize_span
from app.db.models import Chunk, Document
from app.features.answerability import Answer
from app.retrieval.candidate import Candidate
from app.scoring.scorer import DEFAULTS, breakdown, load_weights, preliminary, score
from app.temporal.scope import parse_scope


def item(key: str, span: str = "500") -> Candidate:
    doc = Document(
        doc_id=key,
        title=key,
        issuer=key,
        source_type="official_circular",
        authority=0.85,
        published_date=date(2025, 1, 1),
        valid_from=date(2025, 1, 1),
        valid_to=None,
    )
    return Candidate(
        Chunk(chunk_id=key + "#1", doc_id=key, text=span),
        doc,
        R=0.8,
        T=1,
        A=0.85,
        E=0.9,
        validity_state="valid",
        answer_span=span,
        answer_sentence=f"Pay {span}.",
    )


class FakeNLI:
    def predict(self, pairs: list[tuple[str, str]]) -> list[dict[str, float]]:
        return [
            {"contradiction": p, "neutral": 1 - p, "entailment": 0}
            for p in [0.1, 0.8, 0.95, 0.2, 0.4, 0.7][: len(pairs)]
        ]


class FakeQA:
    def answer(self, question: str, texts: list[str]) -> list[Answer]:
        assert question == "What fee?"
        return [Answer(0.9, text, f"Pay {text}.") for text in texts]


@pytest.mark.parametrize(
    ("a", "b", "equal"),
    [
        ("₹500", "Rs. 500", True),
        ("500 rupees", "Rs 500/-", True),
        ("₹500", "₹750", False),
        ("₹500 per paper", "Rs. 500 per paper", True),
        ("500.00", "500", True),
        ("₹1,200.50", "Rs. 1200.5", True),
        ("Jeans!", "jeans", True),
        ("80%", "75%", False),
        ("24×7", "08:00–22:00", False),
        ("Rs 0500", "500", True),
    ],
)
def test_normalize(a: str, b: str, equal: bool) -> None:
    assert (normalize_span(a) == normalize_span(b)) == equal


def test_filter() -> None:
    a, b = item("a"), item("b", "750")
    assert eligible_pairs([a, b]) == [(a, b)]
    for other in [item("a", "750"), item("c", "Rs. 500")]:
        assert not eligible_pairs([a, other])
    from app.config import get_settings

    b.E = get_settings().TAU_ANS / 2
    assert not eligible_pairs([a, b])
    b.E = get_settings().TAU_ANS
    assert eligible_pairs([a, b])
    b.set_aside_reason = "expired"
    assert not eligible_pairs([a, b])
    many = [item(str(i)) for i in range(10)]
    b.set_aside_reason = None
    assert not eligible_pairs([*many, b])
    b.preliminary = 1
    assert len(eligible_pairs([*many, b])) == 9


@pytest.mark.parametrize(
    ("rule", "reason"),
    [
        ("supersedes", "superseded"),
        ("authority", "overridden_by_authority"),
        ("same_issuer_recency", "overridden_by_recency"),
        (None, None),
    ],
)
@pytest.mark.usefixtures("similar_sentences")
def test_resolution(rule: str | None, reason: str | None) -> None:
    a, b = item("a"), item("b", "750")
    b.document.published_date = date(2025, 1, 5)
    if rule:
        a.document.issuer = b.document.issuer
    if rule == "supersedes":
        b.document.supersedes = "a"
        a.A, b.A = 0.9, 0.2
    if rule == "authority":
        a.A, b.A = 0.5, 0.7
        b.document.published_date = date(2024, 12, 1)
    (conflict,) = detect([a, b], 0.7, 0.2, FakeNLI())
    assert conflict.contradiction_prob == 0.8
    assert conflict.resolution == rule and conflict.resolved == bool(rule)
    assert conflict.winner == ("b#1" if rule else None)
    assert a.set_aside_reason == reason and b.set_aside_reason is None
    assert a.C == b.C == (0 if rule else 0.8)


@pytest.mark.usefixtures("similar_sentences")
def test_max_penalty() -> None:
    items = [item("a"), item("b", "750"), item("c", "800")]
    assert len(detect(items, 0.7, 0.2, FakeNLI())) == 3
    assert [i.C for i in items] == [0.95, 0.8, 0.95]


def test_weights(tmp_path: Path) -> None:
    path = tmp_path / "nested/weights.json"
    assert load_weights(path) == DEFAULTS
    path.write_text('{"alpha":1,"beta":0,"gamma":0,"delta":0,"lambda":0}')
    a = item("a")
    assert preliminary(a, load_weights(path)) == 0.8
    a.C = 0.8
    assert preliminary(a, DEFAULTS) == pytest.approx(0.8725)
    assert breakdown(a, DEFAULTS).S == pytest.approx(0.6325)


@pytest.mark.usefixtures("similar_sentences")
def test_score() -> None:
    a, b, c = item("a"), item("b", "750"), item("c", "100")
    c.set_aside_reason = "expired"
    c.validity_state = "expired"
    evidence, aside, conflicts, times = score(
        "What fee in 2025?",
        parse_scope("in 2025"),
        [a, b, c],
        1,
        qa=FakeQA(),
        nli=FakeNLI(),
    )
    assert [e.id for e in evidence] == [1]
    assert aside[0].id == 0 and aside[0].scores.E == 0.9
    assert evidence[0].scores.C == 0.8
    assert not conflicts[0].resolved and times["scoring"] >= 0


def test_interval_and_relevance_guards() -> None:
    a, b = item("v1", "75%"), item("v2", "80%")
    a.document.valid_from = date(2019, 7, 1)
    a.document.valid_to = date(2023, 6, 30)
    b.document.valid_from = date(2023, 7, 1)
    b.document.supersedes = "v1"
    from app.temporal.validity import partition

    kept, aside = partition([a, b], parse_scope("attendance in 2023"))
    assert kept == [a, b] and not aside
    assert detect(kept, 0.7, 0.2, FakeNLI()) == []
    assert not any(i.set_aside_reason for i in kept)
    a.document.valid_to = b.document.valid_from
    assert eligible_pairs(kept, 0.8, 0.9)
    assert not eligible_pairs(kept, 0.81, 0.9)


def test_cosine_guard(monkeypatch: pytest.MonkeyPatch) -> None:
    import numpy as np

    from app.conflict import detector

    class Different:
        def encode(self, texts: list[str]) -> np.ndarray:
            return np.eye(len(texts))

    monkeypatch.setattr(detector, "get_embedder", Different)
    assert not detect([item("a"), item("b", "750")], 0.7, 0.2, FakeNLI())
