import json
from pathlib import Path

import chromadb
import numpy as np
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.config import get_settings
from app.db.models import Chunk
from app.db.session import engine_for
from app.ingestion.indexer import get_embedder, tokenize
from app.main import app
from tests.test_corpus import DATA


class FakeEmbedder:
    def encode(self, texts: list[str]) -> np.ndarray:
        return np.array([[len(text), 1] for text in texts])


def test_ingest_api(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    settings = get_settings()
    directory = tmp_path / "index"
    db = tmp_path / "metadata.db"
    monkeypatch.setattr(settings, "INDEX_DIR", str(directory))
    monkeypatch.setattr(settings, "SQLITE_PATH", str(db))
    monkeypatch.setattr(settings, "CORPUS_DIR", str(DATA / "corpus"))
    monkeypatch.setitem(app.dependency_overrides, get_embedder, FakeEmbedder)
    client = TestClient(app)
    assert client.get("/api/health").json()["index_ready"] is False
    assert client.get("/api/documents").json() == []
    assert client.get("/api/documents/unknown").status_code == 404
    assert client.get("/api/examples").json() == json.loads(
        (DATA / "eval/examples.json").read_text()
    )
    first = client.post("/api/ingest")
    assert first.status_code == 200
    counts = first.json()
    assert counts["chunks"] >= counts["documents"] == 26
    assert client.post("/api/ingest").json() == counts
    assert client.get("/api/health").json()["index_ready"] is True
    docs = client.get("/api/documents").json()
    assert len(docs) == counts["documents"]
    assert docs[-1]["valid_from"] is None
    assert all("content" not in doc for doc in docs)
    timeline = client.get("/api/topics/hostel-fee/timeline").json()
    assert timeline == client.get("/api/documents?topic=hostel-fee").json()
    assert [doc["version"] for doc in timeline] == [1, 2, 3]
    assert timeline[0]["superseded_by"] == timeline[1]["doc_id"]
    assert timeline[-1]["superseded_by"] is None
    assert client.get("/api/documents/unknown").status_code == 404
    detail = client.get("/api/documents/attendance-policy-v2").json()
    assert "80%" in detail["content"] and detail["authority"] == 0.9
    payload = json.loads((directory / "bm25.json").read_text())
    with Session(engine_for(db.resolve())) as session:
        chunks = {chunk.chunk_id: chunk for chunk in session.exec(select(Chunk))}
    assert len(chunks) == len(payload["chunk_ids"]) == counts["chunks"]
    assert payload["corpus"] == [
        tokenize(chunks[key].embed_text) for key in payload["chunk_ids"]
    ]
    collection = chromadb.PersistentClient(
        path=str(directory / "chroma")
    ).get_collection("chunks", embedding_function=None)
    assert collection.count() == len(chunks)
    result = collection.get(include=["embeddings", "metadatas"])
    assert set(result["ids"]) == set(chunks)
    assert np.allclose(np.linalg.norm(result["embeddings"], axis=1), 1)
    for meta in result["metadatas"]:
        assert None not in meta.values()
        assert isinstance(meta["published_date"], str)
