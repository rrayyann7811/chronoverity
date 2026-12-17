"""Corpus and ingestion endpoints (AGENTS.md §7)."""

import json
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.config import ROOT, get_settings
from app.db.models import Document
from app.db.session import engine_for
from app.ingestion.indexer import Embedder, get_embedder, index_ready, rebuild
from app.schemas import DocumentDetail, DocumentSummary

router = APIRouter()


@router.post("/ingest")
def ingest(embedder: Annotated[Embedder, Depends(get_embedder)]) -> dict[str, int]:
    return rebuild(get_settings(), embedder)


@router.get("/documents")
def documents(topic: str | None = None) -> list[DocumentSummary]:
    settings = get_settings()
    if not index_ready(settings):
        return []
    query = select(Document)
    if topic is not None:
        query = query.where(Document.topic == topic)
    query = query.order_by(Document.valid_from.asc().nulls_last(), Document.doc_id)
    with Session(engine_for(settings.database_path.resolve())) as session:
        return [
            DocumentSummary.model_validate(doc, from_attributes=True)
            for doc in session.exec(query)
        ]


@router.get("/documents/{doc_id}")
def document(doc_id: str) -> DocumentDetail:
    settings = get_settings()
    if index_ready(settings):
        with Session(engine_for(settings.database_path.resolve())) as session:
            doc = session.get(Document, doc_id)
            if doc:
                return DocumentDetail.model_validate(doc, from_attributes=True)
    raise HTTPException(status_code=404, detail="Document not found")


@router.get("/topics/{topic}/timeline")
def timeline(topic: str) -> list[DocumentSummary]:
    return documents(topic)


@router.get("/examples")
def examples() -> list[dict[str, str | None]]:
    path = ROOT / "data/eval/examples.json"
    return json.loads(path.read_text(encoding="utf-8"))
