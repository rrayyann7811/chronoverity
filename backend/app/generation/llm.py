"""Lazy chat providers, deterministic extraction and SQLite caching (§5.2)."""

import hashlib
import json
import random
import re
import sqlite3
import time
from contextlib import closing
from email.utils import parsedate_to_datetime
from functools import lru_cache
from typing import Protocol

import httpx
from openai import APIStatusError, OpenAI

from app.config import ROOT, Settings, get_settings
from app.db.models import Chunk
from app.features.answerability import containing_sentence
from app.generation.prompts import UNSUPPORTED, Prompt
from app.schemas import AnswerStatus as Status
from app.schemas import Evidence
from app.text import model_text, split_sentences

Messages = list[dict[str, str]]


class LLM(Protocol):
    def complete(
        self, messages: Messages, temperature: float, max_tokens: int
    ) -> str: ...


def strip_reasoning(text: str) -> str:
    text = re.sub(
        r"<think\b[^>]*>.*?(?:</think>|$)", "", text, flags=re.IGNORECASE | re.DOTALL
    ).strip()
    text = re.split(r"</think>", text, flags=re.IGNORECASE)[-1]
    parts = re.split(
        r"(?im)^\s*(?:#{1,4}\s*|\*\*)?(?:final(?: answer| response)?|answer|response)\s*:\s*(?:\*\*)?\s*",
        text,
    )
    if len(parts) > 1:
        return parts[-1].strip()
    return re.sub(
        r"(?is)^\s*(?:reasoning:|analysis:|let['’]s think|i (?:need to|should|will) ).*?(?:\n\s*\n|$)",
        "",
        text,
    ).strip()


def retry_delay(header: str | None, attempt: int) -> float:
    """§5.2. Respect both delta seconds and HTTP dates, with jitter otherwise."""
    if header:
        try:
            return max(0.0, float(header))
        except ValueError:
            try:
                return max(0.0, parsedate_to_datetime(header).timestamp() - time.time())
            except (TypeError, ValueError, OverflowError):
                pass
    return 2**attempt + random.uniform(0, 0.5)


class RemoteLLM:
    def __init__(self, settings: Settings, model: str) -> None:
        self.settings = settings
        self.model = model

    def request(self, messages: Messages, temperature: float, max_tokens: int) -> str:
        raise NotImplementedError

    def _complete(self, messages: Messages, temperature: float, max_tokens: int) -> str:
        for attempt in range(5):
            try:
                return strip_reasoning(self.request(messages, temperature, max_tokens))
            except (APIStatusError, httpx.HTTPStatusError) as exc:
                response = exc.response
                if attempt == 4 or not (
                    response.status_code == 429 or 500 <= response.status_code < 600
                ):
                    raise
                time.sleep(retry_delay(response.headers.get("Retry-After"), attempt))
        raise AssertionError("unreachable")

    def complete(self, messages: Messages, temperature: float, max_tokens: int) -> str:
        if not self.settings.LLM_CACHE:
            return self._complete(messages, temperature, max_tokens)
        path = ROOT / self.settings.LLM_CACHE_PATH
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(
            [self.model, messages, float(temperature), max_tokens], sort_keys=True
        )
        key = hashlib.sha256(payload.encode()).hexdigest()
        with closing(sqlite3.connect(path)) as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS responses (key TEXT PRIMARY KEY, answer TEXT NOT NULL)"
            )
            row = db.execute(
                "SELECT answer FROM responses WHERE key=?", (key,)
            ).fetchone()
            if row:
                return row[0]
            answer = self._complete(messages, temperature, max_tokens)
            with db:
                db.execute(
                    "INSERT OR REPLACE INTO responses VALUES (?,?)", (key, answer)
                )
            return answer


class OpenAICompatibleLLM(RemoteLLM):
    def __init__(self, settings: Settings, client: httpx.Client | None = None) -> None:
        super().__init__(settings, settings.OPENAI_COMPAT_MODEL)
        if not self.model or not settings.OPENAI_COMPAT_API_KEY:
            raise ValueError(
                "Configure OPENAI_COMPAT_MODEL and OPENAI_COMPAT_API_KEY for generation"
            )
        self.client = OpenAI(
            api_key=settings.OPENAI_COMPAT_API_KEY,
            base_url=settings.OPENAI_COMPAT_BASE_URL,
            http_client=client,
            timeout=settings.LLM_TIMEOUT_S,
            max_retries=0,
        )

    def request(self, messages: Messages, temperature: float, max_tokens: int) -> str:
        result = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return result.choices[0].message.content or ""


class OllamaLLM(RemoteLLM):
    def __init__(self, settings: Settings, client: httpx.Client | None = None) -> None:
        super().__init__(settings, settings.OLLAMA_MODEL)
        self.client = client or httpx.Client()

    def request(self, messages: Messages, temperature: float, max_tokens: int) -> str:
        response = self.client.post(
            self.settings.OLLAMA_BASE_URL.rstrip("/") + "/api/chat",
            json={
                "model": self.model,
                "messages": messages,
                "stream": False,
                "options": {"temperature": temperature, "num_predict": max_tokens},
            },
            timeout=self.settings.LLM_TIMEOUT_S,
        )
        return response.raise_for_status().json()["message"]["content"]


def _sentence(item: Evidence) -> str:
    body = model_text(Chunk(text=item.snippet), body_only=True)
    if item.answer_span and item.answer_span in body:
        start = body.index(item.answer_span)
        sentence = containing_sentence(body, start, start + len(item.answer_span))
        return sentence.rstrip(".!?")
    return next(iter(split_sentences(body)), item.answer_span or item.title).rstrip(
        ".!?"
    )


class MockLLM:
    def complete(self, messages: Messages, temperature: float, max_tokens: int) -> str:
        if not isinstance(messages, Prompt):
            raise TypeError("Extractive generation requires build_prompt evidence")
        status = messages.status
        if status == Status.UNSUPPORTED:
            return UNSUPPORTED
        cfg = get_settings()
        sources = [e for e in messages.evidence if e.scores.R >= cfg.TAU_REL]
        if status == Status.CONTESTED:
            sources = [e for e in sources if e.scores.C > 0] or sources
        elif status != Status.INSUFFICIENT:
            sources = [e for e in sources if e.scores.E >= cfg.TAU_ANS] or sources
        sources = sources or messages.evidence
        if not sources:
            return "The available evidence does not establish the requested detail."
        if status == Status.OUTDATED:
            e = sources[0]
            return f"{_sentence(e)} [{e.id}]. This expired on {e.valid_to} and may no longer apply [{e.id}]."
        if status == Status.INSUFFICIENT:
            e = sources[0]
            return f"{_sentence(e)} [{e.id}]. The requested detail is missing from this evidence [{e.id}]."
        answers = []
        windows = set()
        distinct_windows = {(s.valid_from, s.valid_to) for s in sources}
        for e in sources:
            window = (e.valid_from, e.valid_to)
            if window in windows and status != Status.CONTESTED:
                continue
            windows.add(window)
            prefix = f"{e.issuer} reports " if status == Status.CONTESTED else ""
            dates = (
                f" (valid {e.valid_from or 'unknown'} to {e.valid_to or 'open'})"
                if status == Status.PERIOD_SPECIFIC or len(distinct_windows) > 1
                else ""
            )
            for sentence in split_sentences(_sentence(e)):
                answers.append(f"{prefix}{sentence.rstrip('.!?')}{dates} [{e.id}].")
        return " ".join(answers)


@lru_cache
def get_llm() -> LLM:
    settings = get_settings()
    if settings.LLM_PROVIDER == "mock":
        return MockLLM()
    if settings.LLM_PROVIDER == "ollama":
        return OllamaLLM(settings)
    return OpenAICompatibleLLM(settings)
