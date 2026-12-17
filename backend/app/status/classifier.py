"""Local six-way classifier and precision selection (§10.2)."""

import json
from functools import lru_cache
from pathlib import Path
from typing import Any, Protocol

from app.config import ROOT, get_settings
from app.device import resolve_device
from app.schemas import AnswerStatus

Prediction = tuple[AnswerStatus, dict[str, float]]


class Classifier(Protocol):
    def predict(self, text: str) -> Prediction: ...


class StatusClassifier:
    def __init__(self, model: Any, tokenizer: Any, labels: dict[str, int]) -> None:
        if set(labels) != set(AnswerStatus) or sorted(labels.values()) != list(
            range(6)
        ):
            raise ValueError("Invalid classifier label map")
        self.labels = sorted(labels, key=labels.__getitem__)
        self.model = model
        self.tokenizer = tokenizer

    def batch(self, texts: list[str]) -> list[Prediction]:
        """§10.2. Preserve training label order and compute probabilities in fp32."""
        import torch

        results = []
        with torch.inference_mode():
            for i in range(0, len(texts), 8):
                inputs = self.tokenizer(
                    texts[i : i + 8], padding=True, return_tensors="pt"
                )
                if inputs["input_ids"].shape[-1] > 512:
                    raise ValueError("Classifier input exceeds 512 tokens")
                logits = self.model(**inputs.to(self.model.device)).logits
                for values in logits.float().softmax(-1).tolist():
                    probs = dict(zip(self.labels, values, strict=True))
                    if not 0.999 < sum(values) < 1.001:
                        raise ValueError("Invalid classifier probabilities")
                    results.append(
                        (AnswerStatus(max(probs, key=probs.__getitem__)), probs)
                    )
        return results

    def predict(self, text: str) -> Prediction:
        return self.batch([text])[0]


def load(path: Path, device: str, half: bool = False) -> StatusClassifier:
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(
        path, use_fast=False, local_files_only=True
    )
    model = AutoModelForSequenceClassification.from_pretrained(
        path, local_files_only=True
    )
    model.to(device=device, dtype=torch.float16 if half else torch.float32).eval()
    return StatusClassifier(
        model, tokenizer, json.loads((path / "label_map.json").read_text())
    )


def fingerprint(path: Path) -> dict[str, int]:
    return {
        f.name: f.stat().st_mtime_ns
        for f in path.iterdir()
        if f.is_file() and f.suffix in {".safetensors", ".bin", ".json", ".model"}
    }


@lru_cache
def cached(path: Path, device: str) -> StatusClassifier:
    profile = path / "precision.txt"
    half = False
    if device == "mps" and profile.exists():
        data = json.loads(profile.read_text())
        half = data["files"] == fingerprint(path) and data["agreement"] >= 0.99
    return load(path, device, half)


def get_classifier() -> StatusClassifier | None:
    settings = get_settings()
    path = ROOT / settings.STATUS_CLASSIFIER_PATH
    if (
        not all((path / name).exists() for name in ("config.json", "label_map.json"))
        or not any(path.glob("*.safetensors"))
        and not (path / "pytorch_model.bin").exists()
    ):
        return None
    return cached(path, resolve_device(settings.DEVICE))
