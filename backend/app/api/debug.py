"""Scoring and retrieval diagnostics only. No answer generation."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.conflict.nli import NLI, get_nli
from app.features.answerability import QA, get_qa
from app.retrieval.candidate import Candidate
from app.retrieval.retriever import Retriever, get_retriever, timed
from app.scoring.scorer import score
from app.temporal.scope import content_query, parse_scope

router = APIRouter()


class DebugRequest(BaseModel):
    question: str = Field(min_length=1, max_length=500)
    as_of: date | None = None


def debug_retriever() -> Retriever:
    try:
        return get_retriever()
    except FileNotFoundError as exc:
        raise HTTPException(503, detail=str(exc)) from exc


def _item(item: Candidate) -> dict[str, object]:
    return {
        "doc_id": item.document.doc_id,
        "chunk_id": item.chunk.chunk_id,
        "title": item.document.title,
        "bm25_rank": item.bm25_rank,
        "dense_rank": item.dense_rank,
        "rrf_score": item.rrf_score,
        "R": item.R,
        "validity_state": item.validity_state,
        "set_aside_reason": item.set_aside_reason,
        "T": item.T,
    }


@router.post("/debug/retrieve")
def debug_retrieve(
    request: DebugRequest, retriever: Annotated[Retriever, Depends(debug_retriever)]
) -> dict[str, object]:
    timings: dict[str, float] = {}
    with timed(timings, "scope"):
        scope = parse_scope(request.question, request.as_of)
    items = retriever.retrieve(request.question, scope, timings)
    return {
        "scope": scope,
        "content_query": content_query(request.question, scope),
        "kept": [_item(i) for i in items if not i.set_aside_reason],
        "set_aside": [_item(i) for i in items if i.set_aside_reason],
    }


class ScoreRequest(DebugRequest):
    top_k: int = Field(default=6, ge=1, le=10)


@router.post("/debug/score")
def debug_score(
    request: ScoreRequest,
    retriever: Annotated[Retriever, Depends(debug_retriever)],
    qa: Annotated[QA, Depends(get_qa)],
    nli: Annotated[NLI, Depends(get_nli)],
) -> dict[str, object]:
    timings: dict[str, float] = {}
    with timed(timings, "scope"):
        scope = parse_scope(request.question, request.as_of)
        query = content_query(request.question, scope)
    items = retriever.retrieve(request.question, scope, timings)
    evidence, aside, conflicts, stages = score(
        request.question, scope, items, request.top_k, qa=qa, nli=nli
    )
    return {
        "scope": scope,
        "content_query": query,
        "evidence": evidence,
        "set_aside": aside,
        "conflicts": conflicts,
        "answerability_reasons": {
            i.chunk.chunk_id: i.answerability_reason
            for i in items
            if i.answerability_reason
        },
        "timings_ms": timings | stages,
    }
