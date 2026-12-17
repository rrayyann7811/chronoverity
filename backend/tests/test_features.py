from math import exp

import pytest

from app.conflict.nli import probabilities
from app.features.answerability import decode_window
from app.features.authority import authority


@pytest.mark.parametrize(
    ("source", "value"),
    [
        ("regulator", 1),
        ("official_policy", 0.9),
        ("official_circular", 0.85),
        ("department_notice", 0.7),
        ("news", 0.5),
        ("blog", 0.3),
        ("forum", 0.2),
    ],
)
def test_authority(source: str, value: float) -> None:
    assert authority(source) == value
    assert authority(source, 0) == 0


def test_unknown_source() -> None:
    with pytest.raises(ValueError, match="source_type"):
        authority("other", 0.7)


@pytest.mark.parametrize("cls", [0, 4])
def test_decode(cls: int) -> None:
    text = "Pay Rs. 500. The balance is 500."
    start = text.rindex("500")
    ans = decode_window(
        text, [cls, 100, 2], [cls, 100, 1], [None, None, (start, start + 3)], 0
    )
    assert ans.E == pytest.approx(1 / (1 + exp(2 * cls - 3)))
    assert ans.answer_span == "500"
    assert ans.answer_sentence == "The balance is 500."


def test_span_length_and_order() -> None:
    text = "a" * 31
    answer = decode_window(
        text,
        [0, 10] + [0] * 30,
        [0, 0, 5] + [0] * 28 + [20],
        [None] + [(i, i + 1) for i in range(31)],
        0,
    )
    assert answer.answer_span != "a" * 31
    assert decode_window("", [0], [0], [None], 0).E == 0


def test_shuffled_nli() -> None:
    rows = probabilities(
        [[1.0, 2.0, 3.0], [3.0, 1.0, 2.0]],
        {0: "Neutral", 1: "contradiction", 2: "entailment"},
    )
    assert rows[0]["entailment"] == pytest.approx(0.66524096)
    assert rows[1]["neutral"] == pytest.approx(0.66524096)
    assert rows[0]["contradiction"] == pytest.approx(0.24472847)
    assert sum(rows[0].values()) == pytest.approx(1)


def test_section_sentence() -> None:
    from app.features.answerability import containing_sentence

    text = "# Title. Issued yesterday ## 1. Hours Doors open at noon. Next."
    result = containing_sentence(text, text.index("1."), text.index("noon") + 4)
    assert result == "1. Hours Doors open at noon."


def test_window_selection() -> None:
    from types import SimpleNamespace
    from unittest.mock import Mock

    import torch

    from app.features.answerability import ExtractiveQA

    class Batch(dict):
        def sequence_ids(self, index: int) -> list[int | None]:
            return [None, 0, 1]

    qa = ExtractiveQA.__new__(ExtractiveQA)
    qa.tokenizer = Mock(cls_token_id=0)
    qa.tokenizer.encode.return_value = [1]
    qa.tokenizer.return_value = Batch(
        input_ids=torch.tensor([[0, 1, 2]] * 3),
        overflow_to_sample_mapping=torch.tensor([0, 0, 1]),
        offset_mapping=torch.tensor(
            [[[0, 0], [0, 1], span] for span in [[0, 3], [4, 7], [0, 4]]]
        ),
    )
    logits = torch.tensor([[1.0, 10.0, 0.0], [0.0, 10.0, 2.0], [0.0, 10.0, 1.0]])
    qa.model = Mock(
        device="cpu",
        return_value=SimpleNamespace(start_logits=logits, end_logits=logits),
    )
    answers = qa.answer("Which?", ["one two", "four"])
    assert [a.answer_span for a in answers] == ["two", "four"]
    assert qa.tokenizer.call_args.kwargs["stride"] == 128
    assert qa.tokenizer.call_args.kwargs["max_length"] == 384
