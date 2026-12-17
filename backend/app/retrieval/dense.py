"""Dense first-stage retrieval using the normalized M1 collection."""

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

    def search(self, question: str, k: int) -> list[str]:
        """§3 step 2. Normalize the prefixed query to match the unit document vectors."""
        vector = self.embedder.encode([self.prefix + question])[0]
        result = self.collection.query(
            query_embeddings=[(vector / np.linalg.norm(vector)).tolist()],
            n_results=min(k, self.collection.count()),
            include=[],
        )
        return result["ids"][0]
