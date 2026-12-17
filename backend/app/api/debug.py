"""M2 diagnostics only. No answer generation."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.retrieval.candidate import Candidate
from app.retrieval.retriever import Retriever, get_retriever, timed
from app.temporal.scope import parse_scope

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
        "kept": [_item(i) for i in items if not i.set_aside_reason],
        "set_aside": [_item(i) for i in items if i.set_aside_reason],
    }
