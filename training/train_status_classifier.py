"""Standalone Colab entry point (§10.2). Inputs are already formatted."""

import argparse
import json
import os
from pathlib import Path
from typing import Any

import numpy as np
import torch
from datasets import load_dataset
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
    DataCollatorWithPadding,
    EarlyStoppingCallback,
    EvalPrediction,
    Trainer,
    TrainingArguments,
    set_seed,
)

BASE = "microsoft/deberta-v3-xsmall"
LABELS = [
    "CURRENT",
    "OUTDATED",
    "PERIOD_SPECIFIC",
    "CONTESTED",
    "INSUFFICIENT",
    "UNSUPPORTED",
]
IDS = {name: i for i, name in enumerate(LABELS)}
OUT = Path("models/status-classifier")


def metrics(result: EvalPrediction) -> dict[str, Any]:
    """§10.2. Fixed class order for F1 and true-row confusion matrices."""
    y = result.label_ids
    pred = np.argmax(result.predictions, axis=1)
    indices = list(range(len(LABELS)))
    scores = f1_score(y, pred, labels=indices, average=None, zero_division=0)
    return {
        "accuracy": float(accuracy_score(y, pred)),
        "macro_f1": float(scores.mean()),
        "per_class_f1": dict(zip(LABELS, scores.tolist(), strict=True)),
        "confusion_matrix": confusion_matrix(y, pred, labels=indices).tolist(),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-fp16", action="store_true")
    parser.add_argument("--push-to-hub", metavar="REPO")
    parser.add_argument("--data-dir", type=Path, default=Path("."))
    args = parser.parse_args()
    if args.push_to_hub and not os.environ.get("HF_TOKEN"):
        parser.error("Set HF_TOKEN to publish a model")
    set_seed(42)
    data = load_dataset(
        "json",
        data_files={
            s: str(args.data_dir / f"{s}.jsonl") for s in ("train", "val", "test")
        },
    )
    tokenizer = AutoTokenizer.from_pretrained(BASE, use_fast=False)

    def encode(batch: dict[str, list[str]]) -> dict[str, Any]:
        inputs = tokenizer(batch["text"], max_length=512, truncation=False)
        if any(len(ids) > 512 for ids in inputs["input_ids"]):
            raise ValueError(
                "Classifier input exceeds 512 tokens. Regenerate the bundle."
            )
        return {**inputs, "labels": [IDS[label] for label in batch["label"]]}

    data = data.map(encode, batched=True, remove_columns=data["train"].column_names)
    model = AutoModelForSequenceClassification.from_pretrained(
        BASE, num_labels=len(IDS), label2id=IDS, id2label=dict(enumerate(LABELS))
    )
    config = TrainingArguments(
        output_dir=str(OUT),
        num_train_epochs=4,
        learning_rate=3e-5,
        per_device_train_batch_size=16,
        per_device_eval_batch_size=16,
        warmup_ratio=0.1,
        fp16=torch.cuda.is_available() and not args.no_fp16,
        seed=42,
        eval_strategy="epoch",
        save_strategy="epoch",
        save_total_limit=2,
        load_best_model_at_end=True,
        metric_for_best_model="macro_f1",
        greater_is_better=True,
        report_to="none",
        push_to_hub=bool(args.push_to_hub),
        hub_model_id=args.push_to_hub,
        hub_strategy="end",
    )
    trainer = Trainer(
        model=model,
        args=config,
        processing_class=tokenizer,
        data_collator=DataCollatorWithPadding(tokenizer),
        train_dataset=data["train"],
        eval_dataset=data["val"],
        compute_metrics=metrics,
        callbacks=[EarlyStoppingCallback(early_stopping_patience=2)],
    )
    trainer.train()
    trainer.save_model(str(OUT), _internal_call=True)
    tokenizer.save_pretrained(OUT)
    report = {}
    for split in ("val", "test"):
        prediction = trainer.predict(data[split])
        report[split] = metrics(
            EvalPrediction(
                predictions=prediction.predictions, label_ids=prediction.label_ids
            )
        )
    for name, values in [("label_map", IDS), ("metrics", report)]:
        (OUT / f"{name}.json").write_text(json.dumps(values, indent=2) + "\n")
    if args.push_to_hub:
        trainer.push_to_hub()


if __name__ == "__main__":
    main()
