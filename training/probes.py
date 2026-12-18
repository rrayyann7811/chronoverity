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
    """§10.5. Score validation counterfactuals on their recomputed retrieval signals."""
    rows = [
        json.loads(line)
        for line in (ROOT / "data/synthetic_v2/probes.jsonl").read_text().splitlines()
    ]
    return measure(model, rows, "text")


def measure(
    model: StatusClassifier, rows: list[dict[str, str]], field: str
) -> dict[str, dict[str, int]]:
    """§10.5. Compare each intervention against the same original prediction."""
    report = {}
    for kind in ("identical_values", "value_removed", "low_authority"):
        subset = [row for row in rows if row["kind"] == kind]
        before = model.batch([row["original"] for row in subset])
        after = model.batch([row[field] for row in subset])
        correct = sum(
            label == row["expected"]
            for (label, _), row in zip(after, subset, strict=True)
        )
        changes = (
            sum(
                a == ("CONTESTED" if kind == "identical_values" else "CURRENT")
                and (
                    b != "CONTESTED"
                    if kind == "identical_values"
                    else b == "INSUFFICIENT"
                )
                for (a, _), (b, _) in zip(before, after, strict=True)
            )
            if kind != "low_authority"
            else 0
        )
        report[kind] = {
            "total": len(subset),
            "correct": correct,
            "correct_changes": changes,
        }
    return report


def comparison(model: StatusClassifier) -> dict[str, dict[str, dict[str, int]]]:
    from training.probe_signals import paired

    rows = [
        json.loads(line)
        for line in (ROOT / "data/synthetic_v2/probes.jsonl").read_text().splitlines()
    ]
    paired(rows)
    return {field: measure(model, rows, field) for field in ("frozen", "fresh")}
