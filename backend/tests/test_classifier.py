import json
from collections import Counter
from datetime import date
from difflib import SequenceMatcher
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
import torch

from app.config import ROOT, get_settings
from app.schemas import AnswerStatus as Status
from app.status import features
from app.status.classifier import StatusClassifier
from app.status.decide import decide
from tests.test_status import NOW, source


def test_wrapper() -> None:
    labels = {s.value: i for i, s in enumerate(reversed(list(Status)))}
    tokenizer = Mock(return_value=SimpleBatch(input_ids=torch.tensor([[1]])))
    model = Mock(
        device="cpu",
        return_value=SimpleNamespace(logits=torch.tensor([[8.0, 0, 0, 0, 0, 0]])),
    )
    label, probs = StatusClassifier(model, tokenizer, labels).predict("input")
    assert label == Status.UNSUPPORTED and probs[label] > 0.99
    assert sum(probs.values()) == pytest.approx(1)


class SimpleBatch(dict):
    def to(self, device: str) -> "SimpleBatch":
        return self


@pytest.mark.parametrize(
    "mode,relevance,confidence,expected",
    [
        ("hybrid", 0, 1, Status.UNSUPPORTED),
        ("hybrid", 1, 0.59, Status.CURRENT),
        ("hybrid", 1, 0.6, Status.CONTESTED),
        ("hybrid", 1, 0.99, Status.CONTESTED),
        ("classifier", 0, 0.51, Status.CONTESTED),
    ],
)
def test_gate(
    monkeypatch: pytest.MonkeyPatch,
    mode: str,
    relevance: float,
    confidence: float,
    expected: Status,
) -> None:
    monkeypatch.setattr(get_settings(), "STATUS_MODE", mode)
    monkeypatch.setattr(get_settings(), "CLASSIFIER_MIN_CONFIDENCE", 0.6)
    monkeypatch.setattr(features, "token_count", lambda text: 1)
    classifier = Mock()
    probs = {"CONTESTED": confidence, "CURRENT": 1 - confidence}
    classifier.predict.return_value = Status.CONTESTED, probs
    d, _, _ = decide(
        NOW, [source(r=relevance)], [], [], question="Fee?", classifier=classifier
    )
    assert d.status == expected and d.classifier_probs == probs
    assert d.classifier_status == Status.CONTESTED and d.reasons
    assert d.rule_status == (Status.CURRENT if relevance else Status.UNSUPPORTED)
    assert "Fee?" in classifier.predict.call_args.args[0]


def test_before_expired_move(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(get_settings(), "STATUS_MODE", "classifier")
    monkeypatch.setattr(features, "token_count", lambda text: 1)
    model = Mock()
    model.predict.return_value = Status.CURRENT, {"CURRENT": 1}
    d, e, a = decide(
        NOW, [source(r=0)], [source(2, expired=2021)], [], classifier=model
    )
    assert d.rule_status == Status.OUTDATED and e[0].id == 1 and a[0].id == 0
    assert "state=expired" in model.predict.call_args.args[0]


def test_status_validation() -> None:
    directory = ROOT / "data/eval"
    rows = [
        json.loads(line)
        for line in (directory / "status_val.jsonl").read_text().splitlines()
    ]
    assert (
        len(rows) == len({r["question"] for r in rows}) == len({r["id"] for r in rows})
    )
    counts = Counter(row["expected_status"] for row in rows)
    assert set(counts) == set(Status) and min(counts.values()) >= 6
    held = [
        json.loads(line)
        for line in (directory / "handwritten.jsonl").read_text().splitlines()
    ] + json.loads((directory / "examples.json").read_text())
    for row in rows:
        date.fromisoformat(row["as_of"])
        for other in held:
            for normalize in (str, str.casefold):
                assert (
                    SequenceMatcher(
                        None, normalize(row["question"]), normalize(other["question"])
                    ).ratio()
                    < 0.85
                )
