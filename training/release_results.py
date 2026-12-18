"""Shared presentation of frozen evaluation reports."""

import json
from pathlib import Path
from statistics import NormalDist
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def report(name: str) -> dict[str, Any]:
    return json.loads((ROOT / "results" / f"{name}.json").read_text())


def interval(row: dict[str, Any], metric: str = "accuracy") -> str:
    """§10.5. Display the recorded bootstrap bounds."""
    lo, hi = row[metric + "_ci"]
    return f"{row[metric]:.1%} ({lo:.1%}–{hi:.1%})"


def synthetic(row: dict[str, Any], confidence: float) -> str:
    """§10.2. Wilson interval from the synthetic confusion matrix."""
    matrix = row["confusion_matrix"]
    n = sum(map(sum, matrix))
    p = sum(r[i] for i, r in enumerate(matrix)) / n
    z = NormalDist().inv_cdf((1 + confidence) / 2)
    center = (n * p + z * z / 2) / (n + z * z)
    radius = z * (n * p * (1 - p) + z * z / 4) ** 0.5 / (n + z * z)
    return f"{p:.1%} ({center - radius:.1%}–{center + radius:.1%})"
