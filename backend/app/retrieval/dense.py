"""Dense first-stage retrieval using normalized M1 vectors."""

from pathlib import Path

import numpy as np

from app.ingestion.indexer import Embedder


class Dense:
    def __init__(self, directory: Path, embedder: Embedder, prefix: str) -> None:
        import chromadb

        self.client = chromadb.PersistentClient(path=str(directory / "chroma"))
        self.collection = self.client.get_collection("chunks", embedding_function=None)
        self.embedder = embedder
        self.prefix = prefix

    def search_with_cosines(
        self, question: str, k: int, lexical: list[str]
    ) -> tuple[list[str], dict[str, float]]:
        """§3. Compute query cosine for the union, including BM25-only hits."""
        vector = self.embedder.encode([self.prefix + question])[0]
        vector = vector / np.linalg.norm(vector)
        ids = self.collection.query(
            query_embeddings=[vector.tolist()],
            n_results=min(k, self.collection.count()),
            include=[],
        )["ids"][0]
        rows = self.collection.get(
            ids=sorted(set(ids).union(lexical)), include=["embeddings"]
        )
        cosines = rows["embeddings"] @ vector
        return ids, dict(zip(rows["ids"], cosines.tolist(), strict=True))

    def search(self, question: str, k: int) -> list[str]:
        return self.search_with_cosines(question, k, [])[0]
