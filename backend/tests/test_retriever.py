from datetime import date
from math import log

import pytest

from app.config import Settings
from app.db.models import Chunk, Document
from app.ingestion.indexer import tokenize
from app.retrieval.bm25 import BM25
from app.retrieval.retriever import Retriever
from app.temporal.scope import parse_scope


class FakeDense:
    def search_with_cosines(
        self, question: str, k: int, lexical: list[str]
    ) -> tuple[list[str], dict[str, float]]:
        return ["b", "a", "c"][:k], dict.fromkeys("abc", 0.5)


class FakeReranker:
    def logits(self, pairs: list[tuple[str, str]]) -> list[float]:
        return [
            {"attendance": log(3), "fees": 0.0, "clubs": -log(3)}[text]
            for _, text in pairs
        ]


def tiny(enabled: bool = True) -> Retriever:
    corpus = {"a": "attendance", "b": "fees", "c": "clubs"}
    records = {
        key: (
            Chunk(chunk_id=key, doc_id=key, text=text),
            Document(
                doc_id=key,
                title=text,
                valid_from=date(2020, 1, 1),
                valid_to=date(2021, 12, 31) if key == "b" else None,
            ),
        )
        for key, text in corpus.items()
    }
    return Retriever(
        Settings(
            RERANKER_MODEL="fake",
            RERANKER_ENABLED=enabled,
            TOP_K_RERANK=3,
            TOP_K_FIRST_STAGE=3,
        ),
        BM25(list(corpus), [tokenize(text) for text in corpus.values()]),
        FakeDense(),
        records,
        FakeReranker(),
    )


def test_retrieve() -> None:
    times = {}
    items = tiny().retrieve("Attendance?", parse_scope("in 2023"), times)
    assert [i.R for i in items] == pytest.approx([0.75, 0.5, 0.25])
    assert items[0].bm25_rank == 1 and items[0].dense_rank == 2
    assert items[1].set_aside_reason == "expired" and 0 < items[1].T < 1
    assert set(times) == {
        "bm25",
        "dense",
        "fusion",
        "rerank",
        "partition",
        "temporal_score",
    }
    assert min(times.values()) >= 0


def test_disabled() -> None:
    items = tiny(False).retrieve("attendance", parse_scope("in 2021"))
    assert [i.R for i in items] == [1, 1, 0]
    assert all(i.T == 1 for i in items)


def test_cross_encoder_requests_raw_logits(monkeypatch: pytest.MonkeyPatch) -> None:
    import sys
    from types import SimpleNamespace
    from unittest.mock import Mock

    import numpy as np
    from torch.nn import Identity

    from app.retrieval.reranker import CrossEncoderReranker

    factory = Mock()
    factory.return_value.predict.return_value = np.array([log(3), 0, -log(3)])
    monkeypatch.setitem(
        sys.modules, "sentence_transformers", SimpleNamespace(CrossEncoder=factory)
    )
    retriever = tiny()
    retriever.reranker = CrossEncoderReranker("fake", "cpu")
    assert isinstance(factory.call_args.kwargs["activation_fn"], Identity)
    items = retriever.retrieve("attendance", parse_scope("in 2021"))
    assert [i.R for i in items] == pytest.approx([0.75, 0.5, 0.25])
