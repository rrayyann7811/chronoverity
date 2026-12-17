"""Validation-only ranking search (§10.4)."""

import json
from datetime import date
from itertools import product
from statistics import mean

from app.config import ROOT, get_settings
from app.retrieval.retriever import get_retriever
from app.schemas import Evidence
from app.scoring.calibration import load_fit
from app.scoring.scorer import DEFAULTS, score
from app.temporal.scope import parse_scope

Query = tuple[list[Evidence], set[str]]
Weights = dict[str, float]


def collect() -> list[Query]:
    cfg = get_settings()
    if (
        not cfg.RERANKER_ENABLED
        or not load_fit("R", cfg.RERANKER_MODEL)
        or not load_fit("E", cfg.QA_MODEL)
    ):
        raise ValueError("Matching R and E calibration and reranking are required")
    rows = []
    for line in (ROOT / "data/eval/retrieval_val.jsonl").read_text().splitlines():
        row = json.loads(line)
        if row.get("unsupported") or row.get("insufficient") or not row["gold_doc_ids"]:
            continue
        q = row["question"]
        scope = parse_scope(q, date.fromisoformat(row["as_of"]))
        items = get_retriever().retrieve(q, scope)
        evidence, _, _, _ = score(q, scope, items, top_k=len(items))
        order = {item.chunk.chunk_id: i for i, item in enumerate(items)}
        evidence.sort(key=lambda e: order[e.chunk_id])
        rows.append((evidence, set(row["gold_doc_ids"])))
    return rows


def mrr(rows: list[Query], w: Weights) -> float:
    """§10.4. Missing gold contributes zero. Preserve retrieval order on ties."""

    def rank(item: Evidence) -> float:
        """§8.1. Final score on fixed calibrated features."""
        x = item.scores
        return (
            w["alpha"] * x.R
            + w["beta"] * x.T
            + w["gamma"] * x.A
            + w["delta"] * x.E
            - w["lambda"] * x.C
        )

    return mean(
        next(
            (
                1 / i
                for i, e in enumerate(sorted(items, key=rank, reverse=True), 1)
                if e.doc_id in gold
            ),
            0.0,
        )
        for items, gold in rows
    )


def distance(w: Weights) -> float:
    """§10.4. L1 distance from the original settings."""
    return round(sum(abs(w[k] - v) for k, v in DEFAULTS.items()), 8)


def fit_weights(rows: list[Query]) -> tuple[Weights, list[tuple[float, Weights]]]:
    """§10.4. Enumerate integer tenths, preferring stability within 0.005."""
    results = []
    for a, b, c in product(range(11), repeat=3):
        d = 10 - a - b - c
        if d < 0:
            continue
        for penalty in range(6):
            w = dict(
                zip(DEFAULTS, [x / 10 for x in (a, b, c, d, penalty)], strict=True)
            )
            results.append((mrr(rows, w), w))
    results.sort(key=lambda pair: (-pair[0], distance(pair[1])))
    chosen = min(
        (w for value, w in results if value >= results[0][0] - 0.005), key=distance
    )
    return chosen, results[:10]


def main() -> None:
    rows = collect()
    chosen, top = fit_weights(rows)
    lines = [
        "# Validation weight search",
        "",
        f"{len(rows)} answerable queries. 1,716 settings. Fixed post-conflict candidates. Missing gold scores zero. Within 0.005 of best MRR, prefer minimum L1 distance from defaults, then higher MRR and grid order.",
        "",
        "| Setting | α | β | γ | δ | λ | MRR |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for name, w in [
        ("Default", DEFAULTS),
        ("Fitted", chosen),
        *((str(i), w) for i, (_, w) in enumerate(top, 1)),
    ]:
        lines.append(
            f"| {name} | "
            + " | ".join(f"{v:.2f}" for v in w.values())
            + f" | {mrr(rows, w):.6f} |"
        )
    (ROOT / "results/weights_fit.md").write_text("\n".join(lines) + "\n")
    (ROOT / get_settings().WEIGHTS_PATH).write_text(json.dumps(chosen, indent=2) + "\n")


if __name__ == "__main__":
    main()
