import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas import AnswerStatus, AskRequest, AskResponse

client = TestClient(app)


def test_mock_response() -> None:
    question = "What is the minimum attendance requirement?"
    response = client.post("/api/ask", json={"question": question})
    assert response.status_code == 200
    result = AskResponse.model_validate(response.json())
    assert result.question == question
    assert result.status == result.status_decision.status == AnswerStatus.CURRENT
    assert [item.id for item in result.evidence] == [1, 2]
    (previous,) = result.set_aside
    assert previous.id == 0 and previous.set_aside_reason == "superseded"
    (conflict,) = result.conflicts
    assert conflict.resolved and conflict.winner == result.evidence[0].chunk_id
    assert conflict.chunk_b == previous.chunk_id
    assert result.verification and result.verification.passed
    assert result.trace and result.trace.set_aside_count == 1


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"question": ""},
        {"question": "x" * 501},
        {"question": "x", "top_k": 0},
        {"question": "x", "top_k": 11},
        {"question": "x", "as_of": "invalid"},
    ],
)
def test_invalid_request(payload: dict[str, object]) -> None:
    assert client.post("/api/ask", json=payload).status_code == 422


def test_request_limits_and_defaults() -> None:
    assert AskRequest(question="x").model_dump() == {
        "question": "x",
        "top_k": 6,
        "as_of": None,
        "debug": True,
    }
    assert AskRequest(question="x" * 500, top_k=10).top_k == 10
    assert AskRequest(question="x", top_k=1).top_k == 1
