"""Choose a gate using only status validation questions (§10.3)."""

import json
import logging
from datetime import date
from pathlib import Path

from app.config import ROOT
from app.conflict.nli import get_nli
from app.retrieval.retriever import get_retriever
from app.schemas import AnswerStatus, StatusDecision
from app.scoring.scorer import score
from app.status.classifier import Prediction, get_classifier
from app.status.decide import combine
from app.status.features import build_classifier_input
from app.status.rules import apply_status
from app.temporal.scope import parse_scope
from sklearn.metrics import f1_score

from training.memory import measure_mps


def collect(path: Path) -> tuple[list[str], list[StatusDecision], list[Prediction]]:
    model = get_classifier()
    expected = []
    rules = []
    preds = []
    get_nli()
    for line in path.read_text().splitlines():
        row = json.loads(line)
        q = row["question"]
        scope = parse_scope(q, date.fromisoformat(row["as_of"]))
        e, a, c, _ = score(q, scope, get_retriever().retrieve(q, scope))
        if model:
            preds.append(model.predict(build_classifier_input(q, scope, e, a, c)))
        rules.append(apply_status(scope, e, a, c)[0])
        expected.append(row["expected_status"])
    return expected, rules, preds


def tune(
    expected: list[str],
    rules: list[StatusDecision],
    preds: list[Prediction],
    *,
    summary: dict[str, object] | None = None,
) -> str:
    """§10.3. Prefer the higher threshold when validation macro-F1 ties."""

    def metric(values: list[str]) -> float:
        """§10.5. Unweighted mean F1 across six fixed labels."""
        return float(
            f1_score(
                expected,
                values,
                labels=[s.value for s in AnswerStatus],
                average="macro",
                zero_division=0,
            )
        )

    baseline = metric([r.status.value for r in rules])
    lines = [
        "# Status validation",
        "",
        f"{len(expected)} status_val questions. Full rules macro-F1 {baseline:.6f}.",
    ]
    if not preds:
        return "\n".join(
            [
                *lines,
                "",
                "Classifier missing. Tuning unavailable. Retained existing defaults.",
            ]
        )
    grid = {}
    for n in range(50, 96, 5):
        t = n / 100
        grid[t] = metric(
            [
                combine(r, p, "hybrid", t).status.value
                for r, p in zip(rules, preds, strict=True)
            ]
        )
    best = max(grid, key=lambda t: (grid[t], t))
    mode = "hybrid" if grid[best] - baseline >= 0.02 - 1e-12 else "rules"
    if summary is not None:
        summary.update(
            questions=len(expected),
            rules=baseline,
            mode=mode,
            threshold=best,
            grid=grid,
        )
    lines.extend(
        [
            "",
            f"Selected {mode} at {best:.2f}. Ties favor higher thresholds.",
            "",
            "| Threshold | Macro-F1 |",
            "|---:|---:|",
            *(f"| {k:.2f} | {v:.6f} |" for k, v in grid.items()),
        ]
    )
    return "\n".join(lines)


def main() -> None:
    logging.basicConfig(level=logging.INFO)
    with measure_mps():
        data = collect(ROOT / "data/eval/status_val.jsonl")
    summary: dict[str, object] = {}
    report = tune(*data, summary=summary)
    if summary:
        (ROOT / "results/hybrid_tuning.json").write_text(
            json.dumps(summary, indent=2) + "\n"
        )
    (ROOT / "results/hybrid_tuning.md").write_text(report + "\n")
    if not data[2]:
        raise SystemExit(
            "Missing classifier. Install the trained archive before tuning."
        )


if __name__ == "__main__":
    main()
