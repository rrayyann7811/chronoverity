"""Measure document retrieval on the validation split only (§6.3)."""

import json
import logging
from datetime import date
from statistics import mean

from app.config import ROOT
from app.retrieval.candidate import Candidate
from app.retrieval.retriever import Mode, get_retriever
from app.temporal.scope import content_query, parse_scope
from memory import measure_mps

MODES: tuple[Mode, ...] = ("BM25", "Dense", "RRF", "RRF + reranker")


def metrics(items: list[Candidate], gold: set[str]) -> tuple[float, float, float, int]:
    """§6.3, §10.4. Recall is the fraction of gold documents at k, RR uses the first hit."""
    kept = list(
        dict.fromkeys(i.document.doc_id for i in items if not i.set_aside_reason)
    )
    aside = {i.document.doc_id for i in items if i.set_aside_reason}
    rr = next((1 / rank for rank, key in enumerate(kept, 1) if key in gold), 0.0)
    return (
        len(gold.intersection(kept[:1])) / len(gold),
        len(gold.intersection(kept[:5])) / len(gold),
        rr,
        len(gold & aside),
    )


def main() -> None:
    retriever = get_retriever()
    if not retriever.settings.RERANKER_ENABLED:
        raise ValueError("Set RERANKER_ENABLED=true to compare all four configurations")
    rows = {mode: [] for mode in MODES}
    for line in (ROOT / "data/eval/retrieval_val.jsonl").read_text().splitlines():
        row = json.loads(line)
        question = row["question"]
        scope = parse_scope(question, date.fromisoformat(row["as_of"]))
        if not row["gold_doc_ids"]:
            continue
        question = content_query(question, scope)
        rankings = retriever.first_stage(question, {})
        for mode in MODES:
            items = retriever.rank(question, scope, rankings, mode, {})
            rows[mode].append(metrics(items, set(row["gold_doc_ids"])))
    lines = [
        "# Retrieval validation",
        "",
        f"{len(rows['BM25'])} queries. Recall averages the fraction of gold documents found per query. MRR uses the first kept gold document. The last column counts gold documents incorrectly set aside across queries.",
        "",
        "| Configuration | Recall@1 | Recall@5 | MRR | Wrongly set aside |",
        "|---|---:|---:|---:|---:|",
    ]
    configs = {}
    for mode, values in rows.items():
        one, five, rr, aside = zip(*values, strict=True)
        configs[mode] = {
            "recall_1": mean(one),
            "recall_5": mean(five),
            "mrr": mean(rr),
            "wrongly_set_aside": sum(aside),
        }
        lines.append(
            f"| {mode} | {mean(one):.4f} | {mean(five):.4f} | {mean(rr):.4f} | {sum(aside)} |"
        )
    report = "\n".join(lines) + "\n"
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results/retrieval_check.md").write_text(report)
    (ROOT / "results/retrieval_check.json").write_text(
        json.dumps({"queries": len(rows["BM25"]), "configurations": configs}, indent=2)
        + "\n"
    )
    logging.getLogger(__name__).info("\n%s", report)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    with measure_mps():
        main()
