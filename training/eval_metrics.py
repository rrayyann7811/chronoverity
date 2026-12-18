"""Fixed-label evaluation and paired bootstrap (§10.5)."""

from typing import Any

import numpy as np
from app.schemas import AnswerStatus

LABELS = [s.value for s in AnswerStatus]
N = len(LABELS)
RESAMPLES = 1000
CONFIDENCE = 0.95


def scores(matrix: np.ndarray) -> tuple[float, np.ndarray]:
    """§10.5. Six classes, zero F1 when both support and prediction are absent."""
    diag = matrix.diagonal()
    denom = matrix.sum(0) + matrix.sum(1)
    return float(diag.sum() / matrix.sum()), 2 * diag / np.maximum(1, denom)


def metrics(truth: list[str], pred: list[str], seed: int = 42) -> dict[str, Any]:
    """§10.5. Resample question indices with replacement, retaining prediction pairs."""
    if not truth or len(truth) != len(pred):
        raise ValueError("Expected equally sized nonempty samples")
    pairs = np.array(
        [
            LABELS.index(t) * N + LABELS.index(p)
            for t, p in zip(truth, pred, strict=True)
        ]
    )

    def matrix(indices: np.ndarray) -> np.ndarray:
        """§10.5. True labels on rows, predictions on columns."""
        return np.bincount(indices, minlength=N * N).reshape(N, N)

    cm = matrix(pairs)
    acc, f1 = scores(cm)
    draws = np.random.default_rng(seed).choice(pairs, size=(RESAMPLES, len(pairs)))
    boot = [(a, float(f.mean())) for a, f in (scores(matrix(d)) for d in draws)]
    tail = round(50 * (1 - CONFIDENCE), 8)
    intervals = np.percentile(boot, [tail, 100 - tail], axis=0).T.tolist()
    abstain = [LABELS.index(s) for s in ("INSUFFICIENT", "UNSUPPORTED")]
    tp = cm[np.ix_(abstain, abstain)].sum()
    return {
        "accuracy": acc,
        "accuracy_ci": intervals[0],
        "macro_f1": float(f1.mean()),
        "macro_f1_ci": intervals[1],
        "per_class_f1": dict(zip(LABELS, f1.tolist(), strict=True)),
        "confusion_matrix": cm.tolist(),
        "abstention_precision": float(tp / max(1, cm[:, abstain].sum())),
        "abstention_recall": float(tp / max(1, cm[abstain, :].sum())),
        "errors": int(cm.sum() - cm.trace()),
    }
