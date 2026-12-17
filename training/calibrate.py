"""Calibrate on the retrieval validation set only (§§6.3, 8.4–8.6)."""

import json
import logging
from datetime import date
from itertools import combinations, pairwise

from app.config import ROOT
from app.conflict.detector import contradictions, eligible_pairs
from app.conflict.nli import get_nli
from app.features.answerability import get_qa
from app.retrieval.retriever import get_retriever
from app.scoring.scorer import features, load_weights
from app.temporal.scope import content_query, parse_scope
from app.text import split_sentences

DESIGNED = {
    tuple(sorted(pair))
    for pair in [
        ("library-handbook", "library-blog"),
        ("dress-notice", "dress-news"),
        ("reevaluation-exam", "reevaluation-finance"),
    ]
}
Pair = tuple[str, str]


def optimal(
    positive: list[float], negative: list[float]
) -> tuple[float, float, int, int]:
    """§8.6. Maximize (sensitivity + specificity)/2 over all distinct score splits."""
    values = sorted(set(positive + negative))
    cuts = [0.0, *[(a + b) / 2 for a, b in pairwise(values)], 1.0]

    def counts(t: float) -> tuple[int, int]:
        """§8.6. Count true positives and true negatives at the proposed cutoff."""
        return sum(x >= t for x in positive), sum(x < t for x in negative)

    def objective(t: float) -> int:
        """§8.6. Integer numerator of balanced accuracy for exact tie handling."""
        tp, tn = counts(t)
        return tp * len(negative) + tn * len(positive)

    best = max(cuts, key=objective)
    return best, objective(best) / (2 * len(positive) * len(negative)), *counts(best)


def check_pairs(claims: dict[str, str], extracted: dict[Pair, set[Pair]]) -> list[str]:
    """§8.5. Contrast primary claims and QA-selected sentence pairs bidirectionally."""
    pairs = list(combinations(sorted(claims), 2))
    nli = get_nli()
    scores = contradictions([(claims[a], claims[b]) for a, b in pairs], nli)
    primary = dict(zip(pairs, scores, strict=True))
    observed: dict[Pair, float] = {}
    for key, examples in extracted.items():
        observed[key] = max(contradictions(sorted(examples), nli))
    lines = [
        "## Contradiction check",
        "",
        "The first sentence under clause 1 of each current or undated notice tests NLI directly. The last column shows the maximum over eligible QA pairs on validation queries. A dash means the pair never passed the detector filters.",
        "",
        "| Document pair | Primary claims | Eligible QA |",
        "|---|---:|---:|",
    ]
    for key in (
        sorted(DESIGNED)
        + sorted(set(primary) - DESIGNED, key=primary.get, reverse=True)[:5]
    ):
        actual = f"{observed[key]:.6f}" if key in observed else "—"
        lines.append(f"| {' / '.join(key)} | {primary[key]:.6f} | {actual} |")
    negatives = sorted(set(observed) - DESIGNED, key=observed.get, reverse=True)
    lines += [
        "",
        "Highest non-designed pairs passing QA filters across validation queries",
        "",
    ]
    for key in negatives[:5]:
        lines.append(f"- {' / '.join(key)} ({observed[key]:.6f})")
    if not negatives:
        lines.append("No non-designed pairs passed.")
    lines += [
        "",
        "Keep THETA_CONTRA at 0.70. Three designed pairs are too few to fit a reliable cutoff. Lowering it cannot recover pairs rejected before NLI, and unrelated claims can also receive high contradiction scores.",
    ]
    return lines


def main() -> None:
    retriever = get_retriever()
    if not retriever.settings.RERANKER_ENABLED:
        raise ValueError("Calibration requires the reranker")
    qa = get_qa()
    weights = load_weights()
    positive_r, negative_r, positive_e, negative_e = [], [], [], []
    extracted: dict[Pair, set[Pair]] = {}
    path = ROOT / "data/eval/retrieval_val.jsonl"
    for line in path.read_text().splitlines():
        row = json.loads(line)
        q = row["question"]
        scope = parse_scope(q, date.fromisoformat(row["as_of"]))
        items = retriever.retrieve(q, scope)
        features(content_query(q, scope), items, weights, qa)
        for a, b in eligible_pairs(items):
            key = tuple(sorted((a.document.doc_id, b.document.doc_id)))
            extracted.setdefault(key, set()).add((a.answer_sentence, b.answer_sentence))
        if row.get("unsupported"):
            negative_r.append(max(i.R for i in items))
            continue
        gold = [i for i in items if i.document.doc_id in row["gold_doc_ids"]]
        if {i.document.doc_id for i in gold} != set(row["gold_doc_ids"]):
            raise ValueError(f"Missing calibration gold for {row['id']}")
        if row.get("insufficient"):
            negative_e.extend(i.E for i in gold)
        else:
            positive_r.append(max(i.R for i in gold))
            positive_e.extend(i.E for i in gold)
    lines = [
        "# M3 validation calibration",
        "",
        "Only retrieval_val.jsonl was used. Relevance uses one maximum per query including set-aside candidates. Answerability uses one observation per gold chunk. Thresholds maximize balanced accuracy at score midpoints, taking the lowest tied cutoff.",
        "",
        "| Setting | Threshold | True positives | True negatives | Balanced accuracy |",
        "|---|---:|---:|---:|---:|",
    ]
    for name, pos, neg in [
        ("TAU_REL", positive_r, negative_r),
        ("TAU_ANS", positive_e, negative_e),
    ]:
        t, acc, tp, tn = optimal(pos, neg)
        lines.append(
            f"| {name} | {t:.10g} | {tp}/{len(pos)} | {tn}/{len(neg)} | {acc:.4f} |"
        )
    day = date(2026, 12, 15)
    claims = {
        d.doc_id: split_sentences(d.content.split("## 1.", 1)[1].split("\n\n", 1)[1])[0]
        for _, d in retriever.records.values()
        if (d.valid_from or date.min) <= day <= (d.valid_to or date.max)
    }
    lines += ["", *check_pairs(claims, extracted)]
    report = "\n".join(lines) + "\n"
    (ROOT / "results/calibration.md").write_text(report)
    logging.getLogger(__name__).info("\n%s", report)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    main()
