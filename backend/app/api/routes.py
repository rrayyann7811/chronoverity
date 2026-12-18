import json
from pathlib import Path
from typing import Any

import httpx
from fastapi import APIRouter, HTTPException, Request
from openai import OpenAIError

from app import pipeline
from app.api.debug import router as debug_router
from app.api.documents import router as documents_router
from app.config import ROOT, get_settings
from app.ingestion.indexer import index_ready
from app.schemas import (
    AskRequest,
    AskResponse,
    Meta,
    Models,
    RankingWeights,
    Thresholds,
)
from app.scoring.scorer import load_weights
from app.status.classifier import cached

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


REPORTS = frozenset(
    {
        "eval_latest",
        "hybrid_tuning",
        "classifier_training_metrics",
        "classifier_v2_training_metrics",
        "retrieval_check",
        "calibration",
        "probe_comparison",
    }
)


@router.get("/eval/{name}")
def evaluation(name: str) -> dict[str, Any]:
    if name == "latest":
        name = "eval_latest"
    if name not in REPORTS:
        raise HTTPException(404, detail="Unknown evaluation report")
    path = EVAL_PATH if name == "eval_latest" else EVAL_PATH.with_name(f"{name}.json")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise HTTPException(404, detail="No evaluation report available") from exc


@router.get("/meta")
def metadata(request: Request) -> Meta:
    """Read runtime metadata without loading models or exporting provider secrets."""
    cfg = get_settings()
    return Meta(
        version=request.app.version,
        status_mode=cfg.STATUS_MODE,
        classifier_loaded=cached.cache_info().currsize > 0,
        llm_provider=cfg.LLM_PROVIDER,
        llm_model={
            "mock": "mock",
            "ollama": cfg.OLLAMA_MODEL,
            "openai_compatible": cfg.OPENAI_COMPAT_MODEL,
        }[cfg.LLM_PROVIDER],
        weights=RankingWeights.model_validate(load_weights()),
        thresholds=Thresholds.model_validate(cfg, from_attributes=True),
        models=Models(
            embedding=cfg.EMBEDDING_MODEL,
            reranker=cfg.RERANKER_MODEL,
            nli=cfg.NLI_MODEL,
            qa=cfg.QA_MODEL,
            classifier=Path(cfg.STATUS_CLASSIFIER_PATH).name,
        ),
    )
