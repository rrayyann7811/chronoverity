"""Lexical retrieval using the M1 token stream."""

import json
from pathlib import Path

from rank_bm25 import BM25Okapi

from app.ingestion.indexer import tokenize


class BM25:
    def __init__(self, chunk_ids: list[str], corpus: list[list[str]]) -> None:
        self.ids = chunk_ids
        self.index = BM25Okapi(corpus)

    @classmethod
    def load(cls, path: Path) -> "BM25":
        return cls(**json.loads(path.read_text(encoding="utf-8")))

    def search(self, question: str, k: int) -> list[str]:
        """§3 step 2. Rank by BM25 with stable corpus-order ties."""
        scores = self.index.get_scores(tokenize(question))
        return [self.ids[i] for i in (-scores).argsort(kind="stable")[:k]]
