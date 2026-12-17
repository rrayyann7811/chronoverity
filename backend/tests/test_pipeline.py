from pathlib import Path
from unittest.mock import Mock

import httpx
import pytest
from fastapi.testclient import TestClient

from app import pipeline
from app.config import Settings
from app.features.answerability import Answer
from app.generation.llm import MockLLM, OllamaLLM
from app.main import app
from app.retrieval.retriever import Retriever
from app.schemas import AnswerStatus, AskRequest, AskResponse
from app.scoring import scorer
from app.verification import verifier
from tests.test_retriever import tiny
from tests.test_status import TODAY


class Nli:
    def predict(self, pairs: list[tuple[str, str]]) -> list[dict[str, float]]:
        return [{"entailment": 0.9, "contradiction": 0.9} for _ in pairs]


class Extract:
    def __init__(self, answers: set[str]) -> None:
        self.answers = answers

    def answer(self, question: str, texts: list[str]) -> list[Answer]:
        return [Answer(float(text in self.answers), text, text) for text in texts]


def corpus() -> Retriever:
    engine = tiny()
    for _, doc in engine.records.values():
        doc.issuer = doc.doc_id
        doc.source_type = "news"
        doc.published_date = doc.valid_from
    return engine


@pytest.mark.usefixtures("similar_sentences")
@pytest.mark.parametrize(
    "expected,answers",
    [
        ("CURRENT", {"attendance"}),
        ("PERIOD_SPECIFIC", {"attendance"}),
        ("OUTDATED", {"fees"}),
        ("CONTESTED", {"attendance", "clubs"}),
        ("INSUFFICIENT", set()),
        ("UNSUPPORTED", set()),
    ],
)
def test_pipeline(expected: str, answers: set[str]) -> None:
    engine = corpus()
    q = "Rule in 2023?" if expected == "PERIOD_SPECIFIC" else "Rule?"
    llm = MockLLM()
    if expected == "UNSUPPORTED":
        engine.reranker = Mock(logits=lambda pairs: [-100] * len(pairs))
        llm = Mock(complete=Mock(side_effect=AssertionError))
    result = pipeline.ask(
        AskRequest(question=q, as_of=TODAY),
        retriever=engine,
        qa=Extract(answers),
        nli=Nli(),
        llm=llm,
    )
    assert (
        result.status.value == expected
        and result.status_decision.status == result.status
    )
    assert result.trace and result.trace.candidates_first_stage == 3
    assert result.trace.set_aside_count == len(result.set_aside)
    assert set(result.trace.timings_ms) == {
        "scope",
        "retrieve",
        "rerank",
        "features",
        "conflicts",
        "score",
        "status",
        "generate",
        "verify",
    }
    if result.status == AnswerStatus.UNSUPPORTED:
        assert result.verification is None and result.trace.llm_model == "none"
    else:
        assert (
            result.verification
            and result.verification.passed
            and "[1]" in result.answer
        )
    if expected == "OUTDATED":
        assert result.evidence[0].validity_state == "expired"


def test_api_contract_and_cache(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    handler = Mock(
        side_effect=lambda req: httpx.Response(
            200, json={"message": {"content": "Attendance [1][99]."}}
        )
    )
    client = httpx.Client(transport=httpx.MockTransport(handler))
    provider = OllamaLLM(
        Settings(LLM_CACHE=True, LLM_CACHE_PATH=str(tmp_path / "cache.db")), client
    )
    monkeypatch.setattr(pipeline, "get_llm", lambda: provider)
    monkeypatch.setattr(pipeline, "get_retriever", corpus)
    monkeypatch.setattr(scorer, "get_qa", lambda: Extract({"attendance"}))
    monkeypatch.setattr(verifier, "get_nli", Nli)
    api = TestClient(app)
    payload = {"question": "Attendance?", "as_of": "2026-12-15", "top_k": 1}
    for _ in range(2):
        response = api.post("/api/ask", json=payload)
        assert response.status_code == 200
        data = AskResponse.model_validate(response.json())
        assert data.question == payload["question"] and data.answer == "Attendance [1]."
        assert data.trace and data.trace.llm_model == provider.model
        assert data.verification and data.verification.claims[0].kind == "factual"
        assert len(data.evidence) == 1 and data.set_aside[0].id == 0
    assert handler.call_count == 1
    short = api.post("/api/ask", json={**payload, "debug": False}).json()
    assert "trace" not in short and AskResponse.model_validate(short).trace is None
