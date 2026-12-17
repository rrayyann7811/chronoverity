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
    assert data["content_query"] == "Attendance?"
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


@pytest.mark.usefixtures("similar_sentences")
def test_debug_score(monkeypatch: pytest.MonkeyPatch) -> None:
    from app.conflict.nli import get_nli
    from app.features.answerability import get_qa
    from tests.test_scoring import FakeNLI, FakeQA

    class NumericReranker:
        def logits(self, pairs: list[tuple[str, str]]) -> list[float]:
            return [2.0] * len(pairs)

    retriever = tiny()
    for index, (chunk, doc) in enumerate(retriever.records.values()):
        chunk.text = str(index + 1)
    retriever.reranker = NumericReranker()
    for _, doc in retriever.records.values():
        doc.issuer = doc.doc_id
        doc.published_date = doc.valid_from
        doc.source_type = "news"
        doc.authority = 0.5
    for dependency, factory in [
        (debug_retriever, lambda: retriever),
        (get_qa, FakeQA),
        (get_nli, FakeNLI),
    ]:
        monkeypatch.setitem(app.dependency_overrides, dependency, factory)
    client = TestClient(app)
    payload = {"question": "What fee in 2025?", "top_k": 1}
    result = client.post("/api/debug/score", json=payload).json()
    assert result["content_query"] == "What fee?"
    assert result["scope"]["start"] == "2025-01-01"
    assert len(result["evidence"]) == 1
    assert result["set_aside"][0]["set_aside_reason"] == "expired"
    assert result["conflicts"][0]["contradiction_prob"] == 0.8
    assert {"bm25", "dense", "scope", "features", "scoring"} <= result[
        "timings_ms"
    ].keys()
    assert (
        client.post("/api/debug/score", json={**payload, "top_k": 11}).status_code
        == 422
    )
