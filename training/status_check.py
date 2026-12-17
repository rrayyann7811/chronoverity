"""Run the dated demo with real retrieval and scoring, without generation."""

import json
import logging
from datetime import date

from app.config import ROOT
from app.retrieval.retriever import retrieve
from app.scoring.scorer import score
from app.status.rules import apply_status
from app.temporal.scope import parse_scope


def main() -> None:
    examples = json.loads((ROOT / "data/eval/examples.json").read_text())
    rows = [
        "| Question | Expected | Actual | Reasons | Top documents |",
        "|---|---|---|---|---|",
    ]
    passed = 0
    for example in examples:
        q = example["question"]
        expected = example["status"]
        scope = parse_scope(q, date.fromisoformat(example["as_of"]))
        evidence, aside, conflicts, _ = score(q, scope, retrieve(q, scope))
        decision, selected, _ = apply_status(scope, evidence, aside, conflicts)
        actual = decision.status.value
        if actual != expected:
            logging.getLogger(__name__).warning(
                "%s: %s, %s",
                q,
                [
                    (
                        e.doc_id,
                        round(e.scores.R, 5),
                        round(e.scores.E, 5),
                        e.answer_span,
                        e.set_aside_reason,
                    )
                    for e in evidence + aside
                ],
                conflicts,
            )
        passed += actual == expected
        docs = ", ".join(e.doc_id for e in selected[:3])
        rows.append(
            f"| {q} | {expected} | {actual} | {' '.join(decision.reasons)} | {docs} |"
        )
    report = f"# Status check — {passed}/{len(examples)}\n\n" + "\n".join(rows) + "\n"
    (ROOT / "results/status_check.md").write_text(report)
    logging.getLogger(__name__).info("\n%s", report)
    if passed != len(examples):
        raise SystemExit(1)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
