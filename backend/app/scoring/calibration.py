"""Portable logistic fits for relevance and answerability (§3, §8.4)."""

import json
import logging
from dataclasses import dataclass
from functools import lru_cache
from math import exp
from pathlib import Path

PATH = Path(__file__).with_name("calibration.json")
logger = logging.getLogger(__name__)


def sigmoid(x: float) -> float:
    """§3, §8.4. Stable logistic link for calibrated and fallback scores."""
    return 1 / (1 + exp(-x)) if x >= 0 else exp(x) / (1 + exp(x))


@dataclass(frozen=True)
class Fit:
    features: list[str]
    coefficients: list[float]
    intercept: float
    positive: int
    negative: int

    def predict(self, *values: float) -> float:
        """§3, §8.4. P(y=1) = sigmoid(intercept + dot(coefficients, features))."""
        return sigmoid(
            self.intercept
            + sum(a * b for a, b in zip(self.coefficients, values, strict=True))
        )


@lru_cache
def load_fit(key: str, model: str, path: Path = PATH) -> Fit | None:
    if path.is_file():
        data = json.loads(path.read_text())
        if data[key]["model"] == model:
            return Fit(**data[key]["fit"])
    logger.warning(
        "Missing matching %s calibration for %s at %s, using plain sigmoid",
        key,
        model,
        path,
    )
    return None
