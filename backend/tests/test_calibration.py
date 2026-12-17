from pathlib import Path

import pytest

from app.features.answer_type import expected_type, matches
from app.features.answerability import Answer
from app.scoring.calibration import Fit, load_fit, sigmoid
from app.scoring.scorer import DEFAULTS, features
from tests.test_scoring import item


@pytest.mark.parametrize(
    ("q", "kind"),
    [
        ("How much do I pay?", "NUMERIC"),
        ("How many credits?", "NUMERIC"),
        ("What fee applies?", "NUMERIC"),
        ("What percentage is needed?", "NUMERIC"),
        ("What CGPA do I need for the merit scholarship?", "NUMERIC"),
        ("What's the cut-off?", "NUMERIC"),
        ("What amount should I send?", "NUMERIC"),
        ("What is the cost?", "NUMERIC"),
        ("Minimum attendance?", "NUMERIC"),
        ("Is there a maximum load?", "NUMERIC"),
        ("When does it expire?", "DATE"),
        ("Which date applies?", "DATE"),
        ("Which year was it?", "DATE"),
        ("Till when can I register?", "DATE"),
        ("Are jeans allowed?", "ANY"),
        ("What was the attendance rule?", "ANY"),
        ("Who sets the rules?", "ANY"),
    ],
)
def test_type(q: str, kind: str) -> None:
    assert expected_type(q) == kind


def test_match() -> None:
    assert matches("DATE", "1 July 2024") and matches("DATE", "2024")
    assert not matches("DATE", "annual") and not matches("DATE", "₹500")
    assert matches("NUMERIC", "8.5 CGPA") and not matches("NUMERIC", "cut-off")


def test_scholarship() -> None:
    class QA:
        def answer(self, question: str, texts: list[str]) -> list[Answer]:
            return [Answer(0.99, "cut-off", "A cut-off exists.", 8.0)]

    doc = item("merit-scholarship")
    features("What CGPA do I need for the merit scholarship?", [doc], DEFAULTS, QA())
    assert doc.E == 0 and doc.answerability_reason == "answer type mismatch"


def test_fit(tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    fit = Fit(["logit", "cosine"], [1, 2], -3, 2, 3)
    assert fit.predict(2, 0.5) == 0.5
    assert sigmoid(-1000) == 0
    assert load_fit("R", "fake", tmp_path / "missing.json") is None
    assert "plain sigmoid" in caplog.text


def test_relevance_uses_both_features(monkeypatch: pytest.MonkeyPatch) -> None:
    from app.retrieval import reranker

    class Equal:
        def logits(self, pairs: list[tuple[str, str]]) -> list[float]:
            assert pairs == [("q", "Title\nBody."), ("q", "Title\nBody.")]
            return [0.5, 0.5]

    a, b = item("a"), item("b")
    a.chunk.text = b.chunk.text = "# Title\nIssued by Office\n1. Body."
    a.dense_cosine, b.dense_cosine = 0.1, 0.8
    fit = Fit(["reranker_logit", "dense_cosine"], [2, 1], -1, 1, 1)
    monkeypatch.setattr(reranker, "load_fit", lambda *_: fit)
    items = [a, b]
    reranker.rerank("q", items, Equal(), "fake")
    assert items == [b, a]
    assert b.R == pytest.approx(sigmoid(0.8))


def test_margin_is_calibrated_before_guard(monkeypatch: pytest.MonkeyPatch) -> None:
    from app.scoring import scorer

    class QA:
        def answer(self, question: str, texts: list[str]) -> list[Answer]:
            return [
                Answer(0.2, "2020", "Since 2020.", -2),
                Answer(0.8, "annually", "Annually.", 2),
            ]

    fit = Fit(["qa_margin"], [0.5], 1, 1, 1)
    monkeypatch.setattr(scorer, "load_fit", lambda *_: fit)
    a, b = item("a"), item("b")
    features("When did it start?", [a, b], DEFAULTS, QA())
    assert a.E == 0.5 and b.E == 0
    assert b.answerability_reason == "answer type mismatch"
