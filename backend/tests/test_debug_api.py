import pytest
from fastapi.testclient import TestClient

from app.api.debug import debug_retriever
from app.main import app
from tests.test_retriever import tiny


def test_debug(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(app.dependency_overrides, debug_retriever, lambda: tiny())
    client = TestClient(app)
    response = client.post(
        "/api/debug/retrieve",
        json={"question": "Attendance in 2023?", "as_of": "2021-04-01"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["scope"]["end"] == "2023-12-31"
    assert [i["doc_id"] for i in data["kept"]] == ["a", "c"]
    assert data["set_aside"][0]["set_aside_reason"] == "expired"
    assert set(data["kept"][0]) == {
        "doc_id",
        "chunk_id",
        "title",
        "bm25_rank",
        "dense_rank",
        "rrf_score",
        "R",
        "validity_state",
        "set_aside_reason",
        "T",
    }
    assert client.post("/api/debug/retrieve", json={"question": ""}).status_code == 422
