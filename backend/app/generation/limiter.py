"""Sliding provider budget (§5.2)."""

import logging
import time
from collections import deque
from dataclasses import dataclass
from threading import Lock

from app.config import Settings


@dataclass
class Reservation:
    started: float
    tokens: int


class Limiter:
    def __init__(self, settings: Settings) -> None:
        self.rpm = settings.LLM_MAX_RPM
        self.tpm = settings.LLM_MAX_TPM
        self.window: deque[Reservation] = deque()
        self.lock = Lock()

    def reserve(self, chars: int, max_tokens: int) -> Reservation:
        """§5.2. Reserve estimated tokens until actual usage arrives."""
        estimate = (chars + 3) // 4 + max_tokens
        while True:
            with self.lock:
                now = time.monotonic()
                while self.window and self.window[0].started <= now - 60:
                    self.window.popleft()
                total = sum(item.tokens for item in self.window)
                if not self.window or (
                    len(self.window) < self.rpm and total + estimate <= self.tpm
                ):
                    item = Reservation(now, estimate)
                    self.window.append(item)
                    return item
                delay = 60 - (now - self.window[0].started)
            logging.getLogger(__name__).info("Waiting %.2fs for LLM rate limit", delay)
            time.sleep(delay)

    def reconcile(self, item: Reservation, tokens: int) -> None:
        with self.lock:
            item.tokens = tokens
