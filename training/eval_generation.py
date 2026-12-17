"""Opt-in, quota-checked generation for the full hybrid only (§10.5)."""

from statistics import mean
from typing import Any

import httpx
from app.config import get_settings
from app.generation.llm import LLM, Messages, OpenAICompatibleLLM, RemoteLLM
from app.pipeline import answer_verified
from app.schemas import AnswerStatus, Evidence, TemporalScope
from app.verification.claims import split_claims


def preflight() -> tuple[LLM | None, str]:
    cfg = get_settings()
    if (
        cfg.LLM_PROVIDER != "openai_compatible"
        or not cfg.OPENAI_COMPAT_API_KEY
        or not cfg.LLM_CACHE
    ):
        return (
            None,
            "Skipped. Requires a configured OpenAI-compatible provider and enabled cache.",
        )
    base = cfg.OPENAI_COMPAT_BASE_URL.rstrip("/")
    headers = {"Authorization": "Bearer " + cfg.OPENAI_COMPAT_API_KEY}
    with httpx.Client(headers=headers, timeout=cfg.LLM_TIMEOUT_S) as client:
        response = client.get(base + "/models")
        key = "x-ratelimit-remaining-requests"
        if response.is_success and key not in response.headers:
            # Some providers return quota headers only on completion responses.
            response = client.post(
                base + "/chat/completions",
                json={
                    "model": cfg.OPENAI_COMPAT_MODEL,
                    "messages": [{"role": "user", "content": "OK"}],
                    "max_tokens": 1,
                },
            )
        remaining = response.headers.get(key, "unknown")
        if not response.is_success or not remaining.isdigit() or int(remaining) < 70:
            return None, f"Skipped. {key} = {remaining} (HTTP {response.status_code})."
    return OpenAICompatibleLLM(cfg), f"Preflight {key} = {remaining}."


def generate(
    row: dict[str, Any],
    scope: TemporalScope,
    status: AnswerStatus,
    evidence: list[Evidence],
    llm: LLM,
) -> dict[str, Any]:
    """§10.5. Evaluate returned answers after repair and any fallback."""
    text, check, _ = answer_verified(row["question"], scope, status, evidence, {}, llm)
    facts = (
        [s for s in split_claims(text, len(evidence)) if s.kind == "factual"]
        if check
        else []
    )
    terms = row["expected_answer_contains"]
    return {
        "contains": all(t.casefold() in text.casefold() for t in terms)
        if terms
        else None,
        "facts": len(facts),
        "cited": sum(bool(s.citations) for s in facts),
        "support": check.support_rate if check else None,
        "fallback": bool(check and check.regenerated and not check.passed),
    }


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """§10.5. Containment excludes empty targets, verification excludes skipped answers."""
    checked = [r for r in rows if r["support"] is not None]
    targets = [r for r in rows if r["contains"] is not None]
    return {
        "answered": len(checked),
        "targets": len(targets),
        "answer_contains_accuracy": mean(r["contains"] for r in targets)
        if targets
        else None,
        "citation_validity": sum(r["cited"] for r in rows)
        / max(1, sum(r["facts"] for r in rows)),
        "mean_support_rate": mean(r["support"] for r in checked) if checked else None,
        "fallback_rate": mean(r["fallback"] for r in checked) if checked else None,
    }


class CacheMiss(Exception):
    pass


class CacheOnly(RemoteLLM):
    """Use the provider's existing cache key. No HTTP client or network fallback."""

    def __init__(self) -> None:
        cfg = get_settings()
        super().__init__(cfg, cfg.OPENAI_COMPAT_MODEL)

    def _complete(self, messages: Messages, temperature: float, max_tokens: int) -> str:
        raise CacheMiss
