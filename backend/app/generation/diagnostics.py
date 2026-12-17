"""Request-local diagnostics for the demo runner."""

import json
import logging
from contextvars import ContextVar
from typing import Any

from app.config import ROOT, get_settings
from app.schemas import Verification

attempts: ContextVar[list[float] | None] = ContextVar("attempts", default=None)
response_info: ContextVar[dict[str, Any] | None] = ContextVar(
    "response_info", default=None
)


def record(question: str, attempt: int, result: Verification) -> None:
    rates = attempts.get()
    if rates is None:
        return
    rates.append(result.support_rate)
    info = response_info.get()
    if not info:
        return
    row = dict(
        info,
        max_tokens=get_settings().LLM_MAX_TOKENS,
        question=question,
        attempt=attempt + 1,
        **result.model_dump(),
    )
    line = json.dumps(row, ensure_ascii=False)
    key = get_settings().OPENAI_COMPAT_API_KEY
    with (ROOT / "results/demo_real_attempts.jsonl").open("a") as out:
        out.write((line.replace(key, "[redacted]") if key else line) + "\n")


def check_quota(headers: dict[str, str]) -> None:
    remaining = {
        k: v for k, v in headers.items() if k.startswith("x-ratelimit-remaining")
    }
    if remaining.get("x-ratelimit-remaining-requests") == "0":
        logging.getLogger(__name__).error("Daily quota exhausted %s", remaining)
        raise RuntimeError("Daily request quota exhausted")
