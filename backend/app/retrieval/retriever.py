"""Hybrid retrieval with reusable first-stage rankings (§3 steps 2–4)."""

from collections.abc import Iterator
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path
from time import perf_counter
from typing import Literal, Protocol

from sqlmodel import Session, select

from app.config import Settings, get_settings
from app.db.models import Chunk, Document
from app.db.session import engine_for
from app.features.temporal_score import temporal_score
from app.ingestion.indexer import get_embedder, index_ready
from app.retrieval.bm25 import BM25
from app.retrieval.candidate import Candidate
from app.retrieval.dense import Dense
from app.retrieval.fusion import rrf
from app.retrieval.reranker import Reranker, get_reranker, rerank
from app.schemas import TemporalScope
from app.temporal.scope import content_query
from app.temporal.validity import partition

Mode = Literal["BM25", "Dense", "RRF", "RRF + reranker"]


Rankings = tuple[list[str], list[str], dict[str, float]]


class DenseSearch(Protocol):
    def search_with_cosines(
        self, question: str, k: int, lexical: list[str]
    ) -> tuple[list[str], dict[str, float]]: ...


class Search(Protocol):
    def search(self, question: str, k: int) -> list[str]: ...


@contextmanager
def timed(timings: dict[str, float], stage: str) -> Iterator[None]:
    start = perf_counter()
    yield
    timings[stage] = (perf_counter() - start) * 1000


class Retriever:
    def __init__(
        self,
        settings: Settings,
        bm25: Search,
        dense: DenseSearch,
        records: dict[str, tuple[Chunk, Document]],
        reranker: Reranker | None = None,
    ) -> None:
        self.settings = settings
        self.bm25 = bm25
        self.dense = dense
        self.records = records
        self.reranker = reranker

    def first_stage(self, question: str, timings: dict[str, float]) -> Rankings:
        k = self.settings.TOP_K_FIRST_STAGE
        with timed(timings, "bm25"):
            lexical = self.bm25.search(question, k)
        with timed(timings, "dense"):
            semantic, cosines = self.dense.search_with_cosines(question, k, lexical)
        return lexical, semantic, cosines

    def rank(
        self,
        question: str,
        scope: TemporalScope,
        rankings: Rankings,
        mode: Mode,
        timings: dict[str, float],
    ) -> list[Candidate]:
        with timed(timings, "fusion"):
            lexical, semantic, cosines = rankings
            if mode == "BM25":
                semantic = []
            elif mode == "Dense":
                lexical = []
            bm = {key: i for i, key in enumerate(lexical, 1)}
            dense = {key: i for i, key in enumerate(semantic, 1)}
            scores = rrf(lexical, semantic)
            items = [
                Candidate(
                    *self.records[key],
                    bm.get(key),
                    dense.get(key),
                    score,
                    dense_cosine=cosines[key],
                )
                for key, score in scores.items()
            ]
        with timed(timings, "rerank"):
            model = None
            if mode == "RRF + reranker":
                items = items[: self.settings.TOP_K_RERANK]
                if self.settings.RERANKER_ENABLED:
                    model = self.reranker or get_reranker()
            rerank(question, items, model, self.settings.RERANKER_MODEL)
        with timed(timings, "partition"):
            partition(items, scope)
        with timed(timings, "temporal_score"):
            for item in items:
                item.T = temporal_score(item.document, scope, self.settings.TAU_DAYS)
        return items

    def retrieve(
        self,
        question: str,
        scope: TemporalScope,
        timings: dict[str, float] | None = None,
    ) -> list[Candidate]:
        """Return all reranked candidates with partition annotations, preserving rank."""
        question = content_query(question, scope)
        times = {} if timings is None else timings
        return self.rank(
            question, scope, self.first_stage(question, times), "RRF + reranker", times
        )


@lru_cache(maxsize=1)
def _load(directory: Path, database: Path, revision: int) -> Retriever:
    """Reopen both indexes when ingestion atomically replaces bm25.json."""
    settings = get_settings()
    with Session(engine_for(database)) as session:
        rows = session.exec(select(Chunk, Document).join(Document)).all()
        records = {chunk.chunk_id: (chunk, doc) for chunk, doc in rows}
    return Retriever(
        settings,
        BM25.load(directory / "bm25.json"),
        Dense(directory, get_embedder(), settings.EMBEDDING_QUERY_PREFIX),
        records,
    )


def get_retriever() -> Retriever:
    settings = get_settings()
    if not index_ready(settings):
        raise FileNotFoundError("Run make ingest before retrieval")
    return _load(
        settings.index_path,
        settings.database_path.resolve(),
        (settings.index_path / "bm25.json").stat().st_mtime_ns,
    )


def retrieve(
    question: str, scope: TemporalScope, timings: dict[str, float] | None = None
) -> list[Candidate]:
    return get_retriever().retrieve(question, scope, timings)
