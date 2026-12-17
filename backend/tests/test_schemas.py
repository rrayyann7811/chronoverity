import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas import AskRequest

client = TestClient(app)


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
