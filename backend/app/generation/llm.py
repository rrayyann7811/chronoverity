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
from app.generation.diagnostics import check_quota, response_info
from app.generation.limiter import Limiter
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
        self.limiter = Limiter(settings)
        self.effort: str | None = None

    def request(self, messages: Messages, temperature: float, max_tokens: int) -> str:
        raise NotImplementedError

    def _complete(self, messages: Messages, temperature: float, max_tokens: int) -> str:
        attempt = 0
        while True:
            reservation = self.limiter.reserve(
                sum(len(m["content"]) for m in messages), max_tokens
            )
            response_info.set({})
            try:
                answer = strip_reasoning(
                    self.request(messages, temperature, max_tokens)
                )
                info = response_info.get() or {}
                usage = info.get("usage", {})
                total = usage.get("total_tokens") or (
                    (usage.get("prompt_tokens") or 0)
                    + (usage.get("completion_tokens") or 0)
                )
                if total:
                    self.limiter.reconcile(reservation, total)
                return answer
            except (APIStatusError, httpx.HTTPStatusError) as exc:
                response = exc.response
                if response.status_code == 400 and self.effort:
                    self.effort = None
                    continue
                if response.status_code == 429:
                    check_quota(dict(response.headers))
                if attempt == 4 or not (
                    response.status_code == 429 or 500 <= response.status_code < 600
                ):
                    raise
                time.sleep(retry_delay(response.headers.get("Retry-After"), attempt))
                attempt += 1

    def complete(self, messages: Messages, temperature: float, max_tokens: int) -> str:
        if not self.settings.LLM_CACHE:
            return self._complete(messages, temperature, max_tokens)
        path = ROOT / self.settings.LLM_CACHE_PATH
        path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(
            [
                self.model,
                messages,
                float(temperature),
                max_tokens,
                self.settings.LLM_REASONING_EFFORT,
            ],
            sort_keys=True,
        )
        key = hashlib.sha256(payload.encode()).hexdigest()
        with closing(sqlite3.connect(path)) as db:
            db.execute(
                "CREATE TABLE IF NOT EXISTS responses (key TEXT PRIMARY KEY, answer TEXT NOT NULL)"
            )
            row = db.execute(
                "SELECT answer FROM responses WHERE key=?", (key,)
            ).fetchone()
            if row and row[0].strip():
                return row[0]
            answer = self._complete(messages, temperature, max_tokens)
            if (
                not answer
                or (response_info.get() or {}).get("finish_reason") == "length"
            ):
                return answer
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
        self.effort = settings.LLM_REASONING_EFFORT or None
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
            **({"reasoning_effort": self.effort} if self.effort else {}),
        )
        choice = result.choices[0]
        raw = choice.message.content or ""
        usage = result.usage
        response_info.set(
            {
                "raw_answer": raw,
                "finish_reason": choice.finish_reason,
                "usage": {
                    "total_tokens": getattr(usage, "total_tokens", None),
                    "prompt_tokens": getattr(usage, "prompt_tokens", None),
                    "completion_tokens": getattr(usage, "completion_tokens", None),
                    "reasoning_tokens": getattr(
                        getattr(usage, "completion_tokens_details", None),
                        "reasoning_tokens",
                        None,
                    ),
                },
            }
        )
        return raw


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
        data = response.raise_for_status().json()
        raw = data["message"].get("content") or ""
        response_info.set(
            {
                "raw_answer": raw,
                "finish_reason": data.get("done_reason"),
                "usage": {
                    "prompt_tokens": data.get("prompt_eval_count"),
                    "completion_tokens": data.get("eval_count"),
                },
            }
        )
        return raw


def _sentence(item: Evidence, question: str = "") -> str:
    """§8.7. For insufficient evidence prefer a sentence matching query terms over an unrelated weak span."""
    body = model_text(Chunk(text=item.snippet), body_only=True)
    if question and body:
        terms = set(re.findall(r"\b\w{4,}\b", question.casefold()))

        def overlap(sentence: str) -> int:
            """§8.7. Count distinct content terms shared with the question."""
            return len(terms.intersection(re.findall(r"\w+", sentence.casefold())))

        best = max(split_sentences(body), key=overlap)
        if overlap(best) and (
            not item.answer_span
            or not any(
                item.answer_span in sentence and overlap(sentence)
                for sentence in split_sentences(body)
            )
        ):
            return best.rstrip(".!?")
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
        if status in {Status.OUTDATED, Status.INSUFFICIENT}:
            sources = sources[:1]
        answers = []
        windows = set()
        distinct_windows = {(s.valid_from, s.valid_to) for s in sources}
        for e in sources:
            window = (e.valid_from, e.valid_to)
            if window in windows and status != Status.CONTESTED:
                continue
            windows.add(window)
            if status == Status.CONTESTED:
                answers.append(
                    f"This document was issued by {e.issuer} on {e.published_date} [{e.id}]."
                )
            question = (
                messages[1]["content"].split("\n\n", 1)[0]
                if status == Status.INSUFFICIENT
                else ""
            )
            for sentence in split_sentences(_sentence(e, question)):
                answers.append(f"{sentence.rstrip('.!?')} [{e.id}].")
            if (
                status in {Status.PERIOD_SPECIFIC, Status.OUTDATED}
                or len(distinct_windows) > 1
            ):
                answers.append(
                    f"This document is valid from {e.valid_from or 'an unknown date'} to {e.valid_to or 'further notice'} [{e.id}]."
                )
            if status == Status.OUTDATED:
                answers.append(f"This may no longer apply [{e.id}].")
            if status == Status.INSUFFICIENT:
                answers.append(
                    f"The requested detail is missing from this evidence [{e.id}]."
                )
        return " ".join(answers)


@lru_cache
def get_llm() -> LLM:
    settings = get_settings()
    if settings.LLM_PROVIDER == "mock":
        return MockLLM()
    if settings.LLM_PROVIDER == "ollama":
        return OllamaLLM(settings)
    return OpenAICompatibleLLM(settings)
