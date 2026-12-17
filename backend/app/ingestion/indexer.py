"""Rebuild the local metadata and search indexes (AGENTS.md §§5–6)."""

import json
import logging
import re
from functools import lru_cache
from pathlib import Path
from threading import Lock
from typing import Protocol

import numpy as np
from sqlmodel import Session, SQLModel, delete

from app.config import Settings, get_settings
from app.db.models import Chunk, Document
from app.db.session import engine_for
from app.ingestion.chunker import chunk_document
from app.ingestion.loader import AUTHORITY, load_corpus

_lock = Lock()


class Embedder(Protocol):
    def encode(self, texts: list[str]) -> np.ndarray: ...


class BgeEmbedder:
    def __init__(self, model: str, device: str) -> None:
        import torch
        from sentence_transformers import SentenceTransformer

        if device == "auto":
            device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model = SentenceTransformer(model, device=device)

    def encode(self, texts: list[str]) -> np.ndarray:
        return self.model.encode(texts, convert_to_numpy=True, show_progress_bar=False)


@lru_cache
def get_embedder() -> Embedder:
    settings = get_settings()
    return BgeEmbedder(settings.EMBEDDING_MODEL, settings.DEVICE)


def tokenize(text: str) -> list[str]:
    return re.findall(r"₹?\d+(?:,\d+)*(?:\.\d+)?|[^\W_]+", text.lower())


def index_ready(settings: Settings) -> bool:
    directory = settings.index_path
    return all(
        path.is_file() and path.stat().st_size
        for path in (
            settings.database_path,
            directory / "bm25.json",
            directory / "chroma/chroma.sqlite3",
        )
    )


def _write_vectors(
    directory: Path, docs: dict[str, Document], chunks: list[Chunk], embedder: Embedder
) -> None:
    import chromadb

    vectors = np.asarray(
        embedder.encode([chunk.embed_text for chunk in chunks]), dtype=np.float32
    )
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    if len(vectors) != len(chunks) or not np.isfinite(norms).all() or not norms.all():
        raise ValueError("Expected a finite nonzero embedding per chunk")
    client = chromadb.PersistentClient(path=str(directory / "chroma"))
    if "chunks" in [item.name for item in client.list_collections()]:
        client.delete_collection("chunks")
    collection = client.create_collection("chunks", embedding_function=None)
    collection.add(
        ids=[chunk.chunk_id for chunk in chunks],
        embeddings=vectors / norms,
        documents=[chunk.text for chunk in chunks],
        metadatas=[
            docs[chunk.doc_id].model_dump(
                mode="json", exclude_none=True, exclude={"content"}
            )
            for chunk in chunks
        ],
    )


def rebuild(settings: Settings, embedder: Embedder) -> dict[str, int]:
    with _lock:
        source = load_corpus(settings.corpus_path)
        if not source:
            raise ValueError("No documents in CORPUS_DIR")
        successors = {m.supersedes: m.doc_id for m, _ in source if m.supersedes}
        docs = {}
        chunks = []
        for meta, content in source:
            values = meta.model_dump()
            if meta.authority is None:
                values["authority"] = AUTHORITY[meta.source_type]
            docs[meta.doc_id] = Document(
                **values, content=content, superseded_by=successors.get(meta.doc_id)
            )
            chunks.extend(chunk_document(meta, content))
        directory = settings.index_path
        directory.mkdir(parents=True, exist_ok=True)
        database = settings.database_path
        database.parent.mkdir(parents=True, exist_ok=True)
        bm25 = directory / "bm25.json"
        bm25.unlink(missing_ok=True)
        _write_vectors(directory, docs, chunks, embedder)
        engine = engine_for(database.resolve())
        SQLModel.metadata.create_all(engine)
        with Session(engine, expire_on_commit=False) as session:
            session.exec(delete(Chunk))
            session.exec(delete(Document))
            session.add_all(docs.values())
            session.flush()
            session.add_all(chunks)
            session.commit()
        payload = {
            "chunk_ids": [chunk.chunk_id for chunk in chunks],
            "corpus": [tokenize(chunk.embed_text) for chunk in chunks],
        }
        temp = bm25.with_suffix(".tmp")
        temp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
        temp.replace(bm25)
        return {"documents": len(docs), "chunks": len(chunks)}


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    logging.getLogger(__name__).info(
        "Ingested %s", rebuild(get_settings(), get_embedder())
    )
