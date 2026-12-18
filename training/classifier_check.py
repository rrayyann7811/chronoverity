"""Compare local synthetic predictions with Colab and gate MPS fp16 (§10.2)."""

import gc
import json
import logging
import shutil
from statistics import mean

from app.config import ROOT, get_settings
from app.device import resolve_device
from app.status.classifier import fingerprint, load


def main() -> None:
    """§10.2. Run both precisions sequentially to avoid retaining two models."""
    import torch

    cfg = get_settings()
    path = ROOT / cfg.STATUS_CLASSIFIER_PATH
    device = resolve_device(cfg.DEVICE)
    target = ROOT / "results/classifier_v2_training_metrics.json"
    shutil.copyfile(path / "metrics.json", target)
    expected = json.loads(target.read_text())["test"]["accuracy"]
    rows = [
        json.loads(line)
        for line in (ROOT / "data/synthetic_v2/test.jsonl").read_text().splitlines()
    ]
    texts = [row["text"] for row in rows]

    def predict(half: bool) -> list[str]:
        model = load(path, device, half)
        return [label.value for label, _ in model.batch(texts)]

    baseline = predict(False)
    selected = baseline
    trial = None
    agreement = 0.0
    if device == "mps":
        gc.collect()
        torch.mps.empty_cache()
        try:
            trial = predict(True)
            agreement = mean(a == b for a, b in zip(baseline, trial, strict=True))
            if agreement >= 0.99:
                selected = trial
        except (RuntimeError, ValueError) as exc:
            logging.getLogger(__name__).warning("fp16 unavailable %s", exc)
        (path / "precision.txt").write_text(
            json.dumps({"agreement": agreement, "files": fingerprint(path)})
        )
    accuracy = mean(x == r["label"] for x, r in zip(selected, rows, strict=True))
    report = {
        "device": device,
        "examples": len(rows),
        "agreement": agreement if device == "mps" else None,
        "precision": "fp16" if selected is not baseline else "fp32",
        "accuracy": accuracy,
        "fp32_accuracy": mean(
            x == r["label"] for x, r in zip(baseline, rows, strict=True)
        ),
        "fp16_accuracy": mean(x == r["label"] for x, r in zip(trial, rows, strict=True))
        if trial
        else None,
        "training_accuracy": expected,
    }
    (ROOT / "results/classifier_parity.json").write_text(
        json.dumps(report, indent=2) + "\n"
    )
    if abs(accuracy - expected) > 0.010000001:
        raise ValueError(
            "Local classifier accuracy differs from training by over one point"
        )


if __name__ == "__main__":
    main()
