import json
from typing import Any

import httpx
from fastapi import APIRouter, HTTPException, Request
from openai import OpenAIError

from app import pipeline
from app.api.debug import router as debug_router
from app.api.documents import router as documents_router
from app.config import ROOT, get_settings
from app.ingestion.indexer import index_ready
from app.schemas import AskRequest, AskResponse

router = APIRouter()
router.include_router(documents_router)
router.include_router(debug_router)


@router.get("/health")
def health(request: Request) -> dict[str, str | bool]:
    settings = get_settings()
    return {
        "status": "ok",
        "version": request.app.version,
        "llm_provider": settings.LLM_PROVIDER,
        "status_mode": settings.STATUS_MODE,
        "api_key_configured": bool(settings.OPENAI_COMPAT_API_KEY.strip()),
        "index_ready": index_ready(settings),
    }


@router.post("/ask")
def ask(request: AskRequest) -> AskResponse:
    try:
        return pipeline.ask(request)
    except (FileNotFoundError, pipeline.ProviderUnavailable) as exc:
        raise HTTPException(503, detail=str(exc)) from exc
    except (OpenAIError, httpx.HTTPError) as exc:
        raise HTTPException(502, detail="Generation provider request failed") from exc


EVAL_PATH = ROOT / "results/eval_latest.json"


@router.get("/eval/latest")
def latest_evaluation() -> dict[str, Any]:
    try:
        return json.loads(EVAL_PATH.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise HTTPException(404, detail="No evaluation report available") from exc
