from unittest.mock import Mock

import pytest

from app.generation.llm import MockLLM
from app.pipeline import answer_verified
from app.schemas import AnswerStatus
from app.verification.claims import split_claims
from app.verification.verifier import premises, verify
from tests.test_status import NOW, source


def test_split() -> None:
    items = split_claims(
        "The charge is Rs. 8.50 [1, 2]. It ends in May. [2][1] The documents do not specify a date [2].",
        2,
    )
    assert [(i.text, i.citations, i.kind) for i in items] == [
        ("The charge is Rs. 8.50.", [1, 2], "factual"),
        ("It ends in May.", [2, 1], "factual"),
        ("The documents do not specify a date.", [2], "meta"),
    ]


@pytest.mark.parametrize(
    "text",
    [
        "This may no longer apply.",
        "The requested detail is missing from this evidence.",
        "The knowledge base does not cover this question.",
        "The cut-off is not specified in the provided documents.",
    ],
)
def test_meta(text: str) -> None:
    assert split_claims(text, 0)[0].kind == "meta"


class Exact:
    def predict(self, pairs: list[tuple[str, str]]) -> list[dict[str, float]]:
        return [{"entailment": 0.9 if h in p else 0.1} for p, h in pairs]


def test_windows_and_citation_restriction() -> None:
    a, b = source(), source(2)
    a.snippet = "# Policy\n1. Cats sleep. Dogs run. Trees grow."
    windows = premises(a)
    assert "Cats sleep. Dogs run. Trees grow." in windows
    assert "Policy Cats sleep. Dogs run. Trees grow." not in windows
    result = verify(
        "Cats sleep [2]. Cats sleep. The fee is ₹200 [1, 2]. This may no longer apply.",
        [a, b],
        Exact(),
    )
    assert [c.supported for c in result.claims] == [False, True, True, False]
    assert [c.evidence_id for c in result.claims] == [2, 1, 2, None]
    assert result.passed and result.support_rate == pytest.approx(2 / 3)


def test_metadata_premise_and_threshold() -> None:
    text = "This document was issued by Office 1 on 2019-01-01 and is valid from 2019-01-01 to further notice"
    result = verify(text + " [1]. False [1].", [source()], Exact())
    assert result.support_rate == 0.5 and result.passed
    assert "to 2021-06-30." in premises(source(expired=2021))[-1]
    assert not verify("", [source()], Exact()).passed


@pytest.mark.parametrize(
    "second,passed", [("Apply early [1].", True), ("Also wrong [1].", False)]
)
def test_retry(second: str, passed: bool) -> None:
    llm = Mock(model="test")
    llm.complete.side_effect = ["Unsupported claim [1].", second]
    answer, result, _ = answer_verified(
        "Fee?", NOW, AnswerStatus.CURRENT, [source()], {}, llm, Exact()
    )
    assert result and result.passed == passed and result.regenerated
    assert result.support_rate == 1 and llm.complete.call_count == 2
    assert "exact sentences" in llm.complete.call_args.args[0][0]["content"]
    assert answer == (second if passed else "The fee is ₹100 [1].")
    assert result.claims[0].text == answer.replace(" [1]", "")


def test_policy_prohibition_is_factual() -> None:
    assert (
        split_claims("The documents do not allow refunds [1].", 1)[0].kind == "factual"
    )


def test_low_confidence_context() -> None:
    item = source()
    item.answer_span = "early"
    item.scores.E = 0
    text, result, _ = answer_verified(
        "What payment is needed?",
        NOW,
        AnswerStatus.INSUFFICIENT,
        [
            item.model_copy(
                update={"snippet": "Apply early. Payment is decided annually."}
            )
        ],
        {},
        MockLLM(),
        Exact(),
    )
    assert "Payment is decided annually" in text and result and result.passed


def test_repair_only_supported_uncited_facts() -> None:
    model = Mock()
    model.complete.return_value = (
        "The fee is ₹200. Unknown fact. Apply early [1]. This may no longer apply."
    )
    text, result, _ = answer_verified(
        "Fee?", NOW, AnswerStatus.CURRENT, [source(), source(2)], {}, model, Exact()
    )
    assert (
        text
        == "The fee is ₹200 [2]. Unknown fact. Apply early [1]. This may no longer apply."
    )
    assert result and [c.citation_repaired for c in result.claims] == [
        True,
        False,
        False,
        False,
    ]
    assert not result.claims[1].supported
