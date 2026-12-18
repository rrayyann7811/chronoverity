"""Publish an allowlisted inference snapshot with the authenticated Hub client."""

import json
import logging
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory

from app.config import get_settings
from app.schemas import AskResponse
from app.status.features import build_classifier_input
from app.warmup import MODEL_FILES
from huggingface_hub import HfApi

from training.release_results import ROOT, interval, report, synthetic


def card(repo: str) -> str:
    evaluation = report("eval_latest")
    configs = evaluation["configurations"]
    confidence = evaluation["bootstrap"]["confidence"]
    metrics = report("classifier_v2_training_metrics")
    demo = AskResponse.model_validate(report("demo_mock_contested"))
    example = build_classifier_input(
        demo.question,
        demo.temporal_scope,
        demo.evidence,
        demo.set_aside,
        demo.conflicts,
    )
    probes = report("probe_comparison")
    rows = []
    for name, row in probes["fresh"].items():
        frozen = probes["frozen"][name]
        rows.append(
            f"| {name.replace('_', ' ')} | {frozen['correct']}/{frozen['total']} | {row['correct']}/{row['total']} |"
        )
    return f"""---
license: mit
base_model: microsoft/deberta-v3-xsmall
library_name: transformers
pipeline_tag: text-classification
language: en
---
# ChronoVerity status classifier v2

Fine-tuned from microsoft/deberta-v3-xsmall for English retrieval pipelines.
Predicts how to present retrieved evidence before answer generation. Use it with
ChronoVerity's temporal and conflict rules. A question alone omits essential inputs.

Labels in model order: {", ".join(evaluation["labels"])}.

## Training

Synthetic timelines from four fictional organisations supplied labels by construction.
Each organisation was indexed separately. Retrieval, temporal filtering, QA and conflict
detection produced real pipeline inputs. Fact groups were held out within the training
organisations for testing. An entire organisation was reserved for validation and
checkpoint selection.

## Input and usage

Use build_classifier_input v2 from backend/app/status/features.py. It serializes
the question and scope, kept and temporal set-aside passages, dates, authority,
relevance and answerability buckets, and conflict signals before any rule decision.
This example comes from the fictional Kestrelwood demo.

```python
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch

repo = "{repo}"
text = {example!r}
tokenizer = AutoTokenizer.from_pretrained(repo, use_fast=False)
model = AutoModelForSequenceClassification.from_pretrained(repo).eval()
with torch.inference_mode():
    scores = model(**tokenizer(text, return_tensors="pt")).logits
label = model.config.id2label[scores.argmax().item()]
```

## Accuracy with {confidence:.0%} intervals

| Split or system | Accuracy |
|---|---|
| Synthetic in-domain test | {synthetic(metrics["test"], confidence)} |
| Held-out organisation validation | {synthetic(metrics["val"], confidence)} |
| Kestrelwood classifier alone | {interval(configs["classifier-only"])} |
| Kestrelwood hybrid | {interval(configs["full-hybrid"])} |

Synthetic intervals are Wilson estimates from confusion matrices and ignore shared
fact groups. Kestrelwood uses bootstrap intervals over {evaluation["questions"]}
handwritten questions. Hybrid includes rules and is a system result.

## Shortcut probes and limitations

| Perturbation | Correct with frozen signals | Correct with recomputed signals |
|---|---|---|
{chr(10).join(rows)}

Agreeing duplicates often trigger a false dispute. Removing a value also causes
errors. Recomputing signals only partly helps. Keep the equal-span conflict guard
and evaluate on the target domain before deployment. The small fictional test
cannot establish performance on real policies.

Released under MIT. See LICENSE.
"""


def main() -> None:
    api = HfApi()
    repo = api.whoami()["name"] + "/chronoverity-status-classifier"
    source = ROOT / get_settings().STATUS_CLASSIFIER_PATH
    if json.loads((source / "metrics.json").read_text()) != report(
        "classifier_v2_training_metrics"
    ):
        raise ValueError("Local metrics differ from the v2 release")
    with TemporaryDirectory() as tmp:
        for name in MODEL_FILES:
            copyfile(source / name, Path(tmp) / name)
        copyfile(ROOT / "LICENSE", Path(tmp) / "LICENSE")
        (Path(tmp) / "README.md").write_text(card(repo))
        api.create_repo(repo_id=repo, private=False, exist_ok=True)
        api.upload_folder(
            repo_id=repo,
            folder_path=tmp,
            commit_message="Release ChronoVerity status classifier v2",
        )
    logging.getLogger(__name__).info("Published https://huggingface.co/%s", repo)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
