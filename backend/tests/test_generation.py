import json
from datetime import date
from pathlib import Path
from unittest.mock import Mock

import httpx
import pytest

from app.config import Settings
from app.generation import llm
from app.generation.citations import (
    parse_citations,
    uncited_sentences,
    validate_citations,
)
from app.generation.prompts import UNSUPPORTED, build_prompt, generate_answer
from app.schemas import AnswerStatus as Status
from tests.test_status import PAST, source


@pytest.mark.parametrize("provider", [llm.OpenAICompatibleLLM, llm.OllamaLLM])
def test_http_and_cache(
    provider: type[llm.RemoteLLM], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls = []
    delays = []
    monkeypatch.setattr(llm.time, "sleep", delays.append)
    cfg = Settings(
        _env_file=None,
        LLM_CACHE=True,
        LLM_CACHE_PATH=str(tmp_path / "cache.db"),
        OPENAI_COMPAT_API_KEY="fake",
        OPENAI_COMPAT_MODEL="test",
        LLM_TIMEOUT_S=13,
    )

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(json.loads(request.content))
        assert request.extensions["timeout"]["read"] == 13
        if len(calls) == 1:
            return httpx.Response(429, headers={"Retry-After": "7"}, json={})
        if len(calls) == 2:
            return httpx.Response(503, json={})
        message = {
            "role": "assistant",
            "content": "<think>private</think>Final answer: Answer [1].",
        }
        return httpx.Response(
            200,
            json={"choices": [{"message": message}]}
            if provider is llm.OpenAICompatibleLLM
            else {"message": message},
        )

    client = httpx.Client(transport=httpx.MockTransport(handler))
    model = provider(cfg, client)
    messages = build_prompt("Fee?", PAST, Status.CURRENT, [source()])
    assert model.complete(messages, 0, 50) == "Answer [1]."
    assert delays[0] == 7 and 2 <= delays[1] <= 2.5
    assert provider(cfg, client).complete(messages, 0, 50) == "Answer [1]."
    assert len(calls) == 3
    model.complete(messages, 0, 51)
    model.complete(messages, 0.2, 51)
    assert len(calls) == 5
    if provider is llm.OllamaLLM:
        assert calls[-1]["options"] == {"temperature": 0.2, "num_predict": 51}
    else:
        assert calls[-1]["max_tokens"] == 51


@pytest.mark.parametrize("code,attempts", [(400, 1), (500, 5)])
def test_retry_limit(code: int, attempts: int, monkeypatch: pytest.MonkeyPatch) -> None:
    handler = Mock(side_effect=lambda req: httpx.Response(code))
    monkeypatch.setattr(llm.time, "sleep", Mock())
    model = llm.OllamaLLM(
        Settings(LLM_CACHE=False), httpx.Client(transport=httpx.MockTransport(handler))
    )
    with pytest.raises(httpx.HTTPStatusError):
        model.complete([], 0, 42)
    assert handler.call_count == attempts


@pytest.mark.parametrize(
    "text",
    [
        "<think>hidden\ntext</think>OK",
        "Analysis: secret\n\nOK",
        "Reasoning: stuff\nFinal answer: OK",
        "**Answer:** OK",
        "OK",
    ],
)
def test_clean(text: str) -> None:
    assert llm.strip_reasoning(text) == "OK"


@pytest.mark.parametrize(
    "text,ids,clean",
    [
        ("[1]", [1], "[1]"),
        ("[1, 2]", [1, 2], "[1, 2]"),
        ("[1][2]", [1, 2], "[1][2]"),
        ("[2,3, 1]", [2, 1], "[2, 1]"),
        ("[0]", [], ""),
        ("[99]", [], ""),
        ("Text [8].", [], "Text."),
        ("[2,2]", [2], "[2]"),
        ("[note]", [], "[note]"),
        ("No references", [], "No references"),
    ],
)
def test_citations(text: str, ids: list[int], clean: str) -> None:
    assert parse_citations(text, 2) == ids
    assert validate_citations(text, 2) == clean


def test_missing() -> None:
    assert uncited_sentences("A [1]. B [8]. C. [1][2] Is it true?", 2) == ["B."]


@pytest.mark.parametrize("status", list(Status))
def test_mock_prompt(status: Status) -> None:
    a, b = source(), source(2)
    a.valid_to = date(2021, 6, 30)
    b.valid_from = date(2021, 7, 1)
    prompt = build_prompt("Fee?", PAST, status, [a, b])
    assert "2021-01-01 to 2021-12-31" in prompt[0]["content"]
    assert status.value in prompt[0]["content"]
    assert (
        "[1] (Fees | Office 1 | valid: 2019-01-01 → 2021-06-30 | official_policy) "
        + a.snippet
        in prompt[1]["content"]
    )
    mock = llm.MockLLM()
    answer = mock.complete(prompt, 0, 200)
    assert answer == mock.complete(prompt, 0, 200)
    if status == Status.UNSUPPORTED:
        assert answer == UNSUPPORTED
        assert (
            generate_answer(
                "Fee?",
                PAST,
                status,
                [],
                Mock(complete=Mock(side_effect=AssertionError)),
            )
            == UNSUPPORTED
        )
        return
    assert "The fee is ₹100" in answer and "Apply early" not in answer
    assert not uncited_sentences(answer, 2)
    if status == Status.CONTESTED:
        assert "Office 1" in answer and "Office 2" in answer and "[2]" in answer
    elif status == Status.OUTDATED:
        assert "2021-06-30" in answer and "may no longer apply" in answer
    elif status == Status.INSUFFICIENT:
        assert "missing" in answer
    elif status == Status.PERIOD_SPECIFIC:
        assert "2021-06-30" in answer and "2021-07-01" in answer and "[2]" in answer


def test_factory_mock_and_generated_citations(monkeypatch: pytest.MonkeyPatch) -> None:
    llm.get_llm.cache_clear()
    monkeypatch.setattr(
        llm,
        "get_settings",
        lambda: Settings(LLM_PROVIDER="mock", OPENAI_COMPAT_API_KEY=""),
    )
    try:
        assert isinstance(llm.get_llm(), llm.MockLLM)
        assert (
            generate_answer("Fee?", PAST, Status.CURRENT, [source()])
            == "The fee is ₹100 [1]."
        )
    finally:
        llm.get_llm.cache_clear()
    stub = Mock()
    stub.complete.return_value = "Cost [1, 3][9]."
    assert (
        generate_answer("Fee?", PAST, Status.CURRENT, [source()], stub) == "Cost [1]."
    )


def test_retry_date(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(llm.time, "time", lambda: 1.0)
    assert llm.retry_delay("Thu, 01 Jan 1970 00:00:10 GMT", 0) == 9.0


def test_unicode_generation() -> None:
    model = Mock()
    model.complete.return_value = "Non‑breaking\u00a080\u202f% and 80 % ［１］."
    assert (
        generate_answer("Fee?", PAST, Status.CURRENT, [source()], model)
        == "Non-breaking 80% and 80% [1]."
    )
    assert model.complete.call_args.args[-1] == 1024


def test_contested_limit(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(llm.get_settings(), "LLM_EVIDENCE_MAX", 1)
    items = [source(i) for i in range(1, 4)]
    for item in items[1:]:
        item.scores.C = 0.9
    content = build_prompt("Fee?", PAST, Status.CONTESTED, items)[1]["content"]
    assert "[1]" not in content and "[2]" in content and "[3]" in content
    content = build_prompt("Fee?", PAST, Status.CURRENT, items)[1]["content"]
    assert "[1]" in content and "[2]" not in content


@pytest.mark.parametrize("rpm,tpm", [(1, 1000), (8, 100)])
def test_budget(monkeypatch: pytest.MonkeyPatch, rpm: int, tpm: int) -> None:
    now = [0.0]
    monkeypatch.setattr(llm.time, "monotonic", lambda: now[0])

    def advance(delay: float) -> None:
        now[0] += delay

    monkeypatch.setattr(llm.time, "sleep", advance)
    limiter = llm.Limiter(Settings(LLM_MAX_RPM=rpm, LLM_MAX_TPM=tpm))
    reservation = limiter.reserve(8, 10)
    assert reservation.tokens == 12
    limiter.reconcile(reservation, 90)
    advance(7)
    assert limiter.reserve(8, 10).started == 60


def test_effort_and_length(tmp_path: Path) -> None:
    from app.pipeline import answer_verified
    from tests.test_verification import Exact

    calls = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(json.loads(request.content))
        if len(calls) == 1:
            return httpx.Response(400, json={"error": "unsupported reasoning_effort"})
        return httpx.Response(
            200,
            json={
                "choices": [
                    {
                        "finish_reason": "length" if len(calls) == 2 else "stop",
                        "message": {
                            "role": "assistant",
                            "content": "The fee is ₹100 [1].",
                        },
                    }
                ]
            },
        )

    model = llm.OpenAICompatibleLLM(
        Settings(
            LLM_CACHE_PATH=str(tmp_path / "cache"),
            OPENAI_COMPAT_API_KEY="fake",
            OPENAI_COMPAT_MODEL="test",
        ),
        httpx.Client(transport=httpx.MockTransport(handler)),
    )
    _, result, _ = answer_verified(
        "Fee?", PAST, Status.CURRENT, [source()], {}, model, Exact()
    )
    assert result and result.regenerated and result.passed
    assert [call.get("reasoning_effort") for call in calls] == ["low", None, None]
