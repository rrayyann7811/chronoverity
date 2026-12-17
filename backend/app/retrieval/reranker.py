"""Cross-encoder relevance and the RRF fallback."""

from functools import lru_cache
from math import exp
from typing import Protocol

from app.config import get_settings
from app.device import resolve_device
from app.retrieval.candidate import Candidate


class Reranker(Protocol):
    def logits(self, pairs: list[tuple[str, str]]) -> list[float]: ...


class CrossEncoderReranker:
    def __init__(self, model: str, device: str) -> None:
        from sentence_transformers import CrossEncoder
        from torch.nn import Identity

        # Override the single-label sigmoid so predict returns raw logits.
        self.model = CrossEncoder(
            model, device=resolve_device(device), activation_fn=Identity()
        )

    def logits(self, pairs: list[tuple[str, str]]) -> list[float]:
        return (
            self.model.predict(pairs, batch_size=8, show_progress_bar=False)
            .reshape(-1)
            .tolist()
        )


@lru_cache
def get_reranker() -> Reranker:
    settings = get_settings()
    return CrossEncoderReranker(settings.RERANKER_MODEL, settings.DEVICE)


def rerank(question: str, items: list[Candidate], model: Reranker | None) -> None:
    """§3 step 3. Apply sigmoid once or min-max scale RRF (zero for a flat range)."""
    if not items:
        return
    if model is None:
        values = [item.rrf_score for item in items]
        low, high = min(values), max(values)
        for item in items:
            item.R = (item.rrf_score - low) / (high - low) if high > low else 0.0
    else:
        logits = model.logits([(question, item.chunk.text) for item in items])
        for item, x in zip(items, logits, strict=True):
            item.R = 1 / (1 + exp(-x)) if x >= 0 else exp(x) / (1 + exp(x))
    items.sort(key=lambda item: -item.R)
