"""Shared batched NLI for contradiction and verification (§§8.5, 8.8)."""

from functools import lru_cache
from typing import Protocol

from app.config import get_settings
from app.device import resolve_device


class NLI(Protocol):
    def predict(self, pairs: list[tuple[str, str]]) -> list[dict[str, float]]: ...


def probabilities(
    logits: list[list[float]], id2label: dict[int, str]
) -> list[dict[str, float]]:
    """§8.5. Map softmax columns by model-configured labels, never by position."""
    import torch

    labels = [id2label[i].lower() for i in range(len(id2label))]
    if set(labels) != {"contradiction", "neutral", "entailment"}:
        raise ValueError(f"Unexpected NLI labels: {labels}")
    return [
        dict(zip(labels, row, strict=True))
        for row in torch.tensor(logits, dtype=torch.float32).softmax(-1).tolist()
    ]


class TransformerNLI:
    def __init__(self, name: str, device: str) -> None:
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        self.tokenizer = AutoTokenizer.from_pretrained(name)
        self.model = (
            AutoModelForSequenceClassification.from_pretrained(name)
            .to(resolve_device(device))
            .eval()
        )

    def predict(self, pairs: list[tuple[str, str]]) -> list[dict[str, float]]:
        import torch

        results = []
        with torch.inference_mode():
            for i in range(0, len(pairs), 8):
                batch = self.tokenizer(
                    pairs[i : i + 8],
                    padding=True,
                    truncation=True,
                    max_length=512,
                    return_tensors="pt",
                )
                logits = self.model(**batch.to(self.model.device)).logits
                results.extend(
                    probabilities(logits.tolist(), self.model.config.id2label)
                )
        return results


@lru_cache
def get_nli() -> NLI:
    settings = get_settings()
    return TransformerNLI(settings.NLI_MODEL, settings.DEVICE)
