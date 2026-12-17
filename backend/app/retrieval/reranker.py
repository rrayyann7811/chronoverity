"""Cross-encoder relevance and the RRF fallback."""

from functools import lru_cache
from typing import Protocol

from app.config import get_settings
from app.device import resolve_device
from app.retrieval.candidate import Candidate
from app.scoring.calibration import load_fit, sigmoid
from app.text import model_text


class Reranker(Protocol):
    def logits(self, pairs: list[tuple[str, str]]) -> list[float]: ...


class CrossEncoderReranker:
    def __init__(self, model: str, device: str) -> None:
        import torch
        from sentence_transformers import CrossEncoder
        from torch.nn import Identity

        # Override the single-label sigmoid so predict returns raw logits.
        device = resolve_device(device)
        self.fp16 = device == "mps" and model == "BAAI/bge-reranker-base"
        self.model = CrossEncoder(
            model,
            device=device,
            activation_fn=Identity(),
            model_kwargs={"dtype": "float16"} if self.fp16 else {},
        )

        if self.fp16 and next(self.model.parameters()).dtype != torch.float16:
            raise RuntimeError("BGE reranker must use fp16 on MPS")

    def logits(self, pairs: list[tuple[str, str]]) -> list[float]:
        return (
            self.model.predict(
                pairs, batch_size=4 if self.fp16 else 8, show_progress_bar=False
            )
            .reshape(-1)
            .tolist()
        )


@lru_cache
def get_reranker() -> Reranker:
    settings = get_settings()
    return CrossEncoderReranker(settings.RERANKER_MODEL, settings.DEVICE)


def rerank(
    question: str, items: list[Candidate], model: Reranker | None, model_name: str
) -> None:
    """§3 step 3. Apply fitted relevance or min-max scale RRF (zero for a flat range)."""
    if not items:
        return
    if model is None:
        values = [item.rrf_score for item in items]
        low, high = min(values), max(values)
        for item in items:
            item.R = (item.rrf_score - low) / (high - low) if high > low else 0.0
    else:
        fit = load_fit("R", model_name)
        logits = model.logits([(question, model_text(item.chunk)) for item in items])
        for item, x in zip(items, logits, strict=True):
            item.reranker_logit = x
            item.R = fit.predict(x, item.dense_cosine) if fit else sigmoid(x)
    items.sort(key=lambda item: -item.R)
