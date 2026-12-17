"""Counterfactual edits of the already formatted synthetic test rows (§10.5)."""

import json
import re

from app.config import ROOT
from app.status.classifier import StatusClassifier

VALUE = re.compile(
    r"(?:₹|Rs\. )?\d[\d,]*(?: (?:rupees|days|books|hours|players|visits))?"
)


def perturb(row: dict[str, str]) -> str:
    entity, topic = row["group"].split("/", 1)
    lines = row["text"].splitlines()
    indices = [
        i
        for i, line in enumerate(lines)
        if i and "state=valid " in line and entity in line and topic in line
    ]
    if row["label"] == "CURRENT":
        (i,) = indices
        lines[i] = (
            lines[i].split(" | ", 1)[0] + f" | {entity} reviews the {topic} annually."
        )
    elif row["label"] == "CONTESTED":
        i, j = indices
        value = VALUE.search(lines[i].split(" | ", 1)[1])
        if not value:
            raise ValueError("Missing first value")
        header, body = lines[j].split(" | ", 1)
        changed, n = VALUE.subn(value[0], body)
        if n != 1 or changed == body:
            raise ValueError("Expected exactly one distinct second value")
        lines[j] = header + " | " + changed
    else:
        raise ValueError("Unknown probe type")
    return "\n".join(lines)


def probes(model: StatusClassifier) -> dict[str, dict[str, int]]:
    """§10.5. Count correct changes from a correct original prediction."""
    rows = [
        json.loads(line)
        for line in (ROOT / "data/synthetic/test.jsonl").read_text().splitlines()
    ]
    report = {}
    for label in ("CONTESTED", "CURRENT"):
        subset = [r for r in rows if r["label"] == label][:100]
        if len(subset) != 100:
            raise ValueError("Expected 100 probe pairs per class")
        before = model.batch([r["text"] for r in subset])
        after = model.batch([perturb(r) for r in subset])
        success = sum(
            a == label and (b != label if label == "CONTESTED" else b == "INSUFFICIENT")
            for (a, _), (b, _) in zip(before, after, strict=True)
        )
        report[label] = {"total": len(subset), "correct_changes": success}
    return report
