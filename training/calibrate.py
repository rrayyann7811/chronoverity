"""Validation-only logistic calibration and conflict diagnostics (§§3, 8.4–8.5)."""

import json
import logging
from dataclasses import asdict
from datetime import date
from itertools import pairwise
from statistics import mean

from app.config import ROOT, get_settings
from app.conflict.detector import eligible_pairs, sentence_cosines
from app.conflict.nli import get_nli
from app.features.answerability import get_qa
from app.ingestion.indexer import get_embedder
from app.retrieval.candidate import Candidate
from app.retrieval.retriever import get_retriever
from app.scoring.calibration import PATH, Fit, sigmoid
from app.scoring.scorer import features, load_weights, preliminary
from app.temporal.scope import content_query, parse_scope
from app.text import model_text, split_sentences
from memory import measure_mps
from sklearn.linear_model import LogisticRegression

DESIGNED = [
    ("library-blog", "library-handbook"),
    ("dress-news", "dress-notice"),
    ("reevaluation-exam", "reevaluation-finance"),
]
Sample = tuple[list[float], bool, Candidate]


def optimal(pos: list[float], neg: list[float]) -> tuple[float, float]:
    """§8.6. Maximize balanced accuracy at distinct score midpoints."""
    values = sorted(set(pos + neg))
    cuts = [0.0, *[(a + b) / 2 for a, b in pairwise(values)], 1.0]

    def objective(t: float) -> int:
        """§8.6. Integer numerator of sensitivity plus specificity."""
        return sum(x >= t for x in pos) * len(neg) + sum(x < t for x in neg) * len(pos)

    t = max(cuts, key=objective)
    return t, objective(t) / (2 * len(pos) * len(neg))


def fit_scores(
    key: str, names: list[str], samples: list[Sample], lines: list[str]
) -> tuple[Fit, float]:
    """§8.1. Prefer plain Platt scaling if Brier improves with ≤1 point BA loss."""
    x, y, _ = zip(*samples, strict=True)
    raw = mean((sigmoid(values[0]) - label) ** 2 for values, label, _ in samples)
    results = []
    for weight in ("balanced", None):
        model = LogisticRegression(
            class_weight=weight, random_state=42, max_iter=1000
        ).fit(x, y)
        fit = Fit(
            names,
            model.coef_[0].tolist(),
            float(model.intercept_[0]),
            sum(y),
            len(y) - sum(y),
        )
        pos, neg, errors = [], [], []
        for values, label, item in samples:
            probability = fit.predict(*values)
            errors.append((probability - label) ** 2)
            if key == "E" and item.answerability_reason:
                probability = 0.0
            (pos if label else neg).append(probability)
        threshold, accuracy = optimal(pos, neg)
        results.append((fit, threshold, accuracy, mean(errors)))
    plain = results[1][3] < raw and results[1][2] >= results[0][2] - 0.01
    fit, t, _, _ = results[int(plain)]
    for values, _, item in samples:
        setattr(
            item,
            key,
            0.0 if key == "E" and item.answerability_reason else fit.predict(*values),
        )
    setting = "TAU_REL" if key == "R" else "TAU_ANS"
    for i, (_, cut, ba, loss) in enumerate(results):
        name = ("balanced", "plain")[i]
        marker = " (selected)" if i == plain else ""
        lines.append(
            f"| {setting} {name}{marker} | {cut:.10g} | {ba:.6f} | {raw:.7f} | {loss:.7f} | {fit.positive} / {fit.negative} |"
        )
    return fit, t


def collect() -> tuple[list[Sample], list[Sample], dict[str, list[Candidate]]]:
    retriever = get_retriever()
    if not retriever.settings.RERANKER_ENABLED:
        raise ValueError("Calibration requires a reranker")
    qa = get_qa()
    weights = load_weights()
    relevance, answerability = [], []
    queries = {}
    directory = ROOT / "data/eval"
    for line in (directory / "retrieval_val.jsonl").read_text().splitlines():
        row = json.loads(line)
        q = row["question"]
        scope = parse_scope(q, date.fromisoformat(row["as_of"]))
        items = retriever.retrieve(q, scope)
        features(content_query(q, scope), items, weights, qa)
        queries[row["id"]] = items
        answerable = not (row.get("unsupported") or row.get("insufficient"))
        for item in items:
            gold = item.document.doc_id in row["gold_doc_ids"]
            relevance.append(
                (
                    [item.reranker_logit, item.dense_cosine],
                    bool(answerable and gold),
                    item,
                )
            )
            if answerable or (gold and row.get("insufficient")):
                if item.qa_margin is None:
                    raise ValueError(
                        f"Missing QA margin for {row['id']} {item.chunk.chunk_id}"
                    )
                answerability.append(
                    ([item.qa_margin], bool(answerable and gold), item)
                )
    # Dual-topic controls exercise similarity only. They never enter either fit.
    for line in (directory / "similarity_val.jsonl").read_text().splitlines():
        row = json.loads(line)
        q = row["question"]
        scope = parse_scope(q, date.fromisoformat(row["as_of"]))
        items = retriever.retrieve(q, scope)
        features(content_query(q, scope), items, weights, qa)
        queries[row["id"]] = items
    return relevance, answerability, queries


def similarity(
    queries: dict[str, list[Candidate]],
    r: float,
    e: float,
    rfit: Fit,
    fit: Fit,
    lines: list[str],
) -> float:
    """§8.5. Place the guard between designed claims and eligible validation negatives."""
    weights = load_weights()
    claims = {
        doc.doc_id: split_sentences(model_text(chunk, body_only=True))[0]
        for chunk, doc in get_retriever().records.values()
    }
    pairs = [(claims[a], claims[b]) for a, b in DESIGNED]
    labels = [f"Designed | {a} / {b}" for a, b in DESIGNED]
    for key, items in queries.items():
        for item in items:
            item.R = rfit.predict(item.reranker_logit, item.dense_cosine)
            if item.qa_margin is not None and not item.answerability_reason:
                item.E = fit.predict(item.qa_margin)
            item.preliminary = preliminary(item, weights)
        for a, b in eligible_pairs(items, r, e):
            ids = tuple(sorted((a.document.doc_id, b.document.doc_id)))
            if ids not in DESIGNED:
                labels.append(f"{key} | {' / '.join(ids)}")
                pairs.append((a.answer_sentence, b.answer_sentence))
    scores = sentence_cosines(pairs, get_embedder())
    pos, neg = scores[: len(DESIGNED)], scores[len(DESIGNED) :]
    if not neg:
        threshold = min(pos) / 2
        accuracy = "N/A"
        explanation = "No non-designed validation pair cleared the other guards. The midpoint between zero cosine and the weakest designed pair is provisional. Balanced accuracy needs negatives."
    elif min(pos) > max(neg):
        threshold = (min(pos) + max(neg)) / 2
        accuracy = "1.000000"
        explanation = "The cutoff bisects the gap between the strongest negative and the weakest designed pair."
    else:
        threshold, acc = optimal(pos, neg)
        accuracy = f"{acc:.6f}"
        explanation = "The groups overlap. The cutoff maximizes balanced accuracy over observed score splits."
    lines.extend(
        [
            f"| SIM_MIN | {threshold:.10g} | {accuracy} | — | — | {len(pos)} / {len(neg)} |",
            "",
            "## Conflict guard",
            "",
            explanation,
            "",
            "Designed pairs use their first body claims. Other rows are all non-designed pairs passing the top-ten, R, E, distinct-document, span and interval filters before the cosine test. THETA_CONTRA stays at 0.70.",
            "",
            "| Source | Documents | BGE cosine |",
            "|---|---|---:|",
        ]
    )
    lines.extend(
        f"| {label} | {value:.7f} |"
        for label, value in zip(labels, scores, strict=True)
    )
    # Include verifier memory in the full model comparison.
    get_nli().predict(pairs[: len(DESIGNED)])
    return threshold


def diagnostics(lines: list[str]) -> dict[str, list[dict[str, object]]]:
    """Preserve the published §8.1 validation tables alongside the fitted coefficients."""
    metrics: list[dict[str, object]] = []
    pairs: list[dict[str, object]] = []
    for line in lines:
        if not line.startswith("| ") or line.startswith(("| Setting ", "| Source ")):
            continue
        cells = [value.strip() for value in line.strip("|").split("|")]
        if len(cells) == 3:
            pairs.append(
                {
                    "source": cells[0],
                    "documents": cells[1].split(" / "),
                    "cosine": float(cells[2]),
                }
            )
        else:
            setting, threshold, accuracy, before, after, counts = cells
            positive, negative = map(int, counts.split(" / "))
            metrics.append(
                {
                    "setting": setting,
                    "threshold": float(threshold),
                    "balanced_accuracy": None if accuracy == "N/A" else float(accuracy),
                    "brier_before": None if before == "—" else float(before),
                    "brier_after": None if after == "—" else float(after),
                    "positive": positive,
                    "negative": negative,
                }
            )
    return {"validation": metrics, "conflict_pairs": pairs}


def main() -> None:
    settings = get_settings()
    lines = [
        "# M4a validation calibration",
        "",
        f"Reranker `{settings.RERANKER_MODEL}`. Both logistic fits use only retrieval_val.jsonl. Similarity also uses the separate two-topic validation controls in similarity_val.jsonl (s01–s08). These are in-sample metrics. Select plain scaling if its Brier beats raw sigmoid and balanced accuracy drops by at most one percentage point versus balanced fitting. Brier is mean squared probability error before and after the logistic fit, before type rejection. Thresholds maximize balanced accuracy on the labeled candidates after type rejection for E.",
        "",
        "| Setting | Threshold | Balanced accuracy | Brier before | Brier after | Positive / negative |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    rel, ans, queries = collect()
    rfit, r = fit_scores("R", ["reranker_logit", "dense_cosine"], rel, lines)
    efit, e = fit_scores("E", ["qa_margin"], ans, lines)
    sim = similarity(queries, r, e, rfit, efit, lines)
    data = {
        "fit_date": date.today().isoformat(),
        "R": {"model": settings.RERANKER_MODEL, "fit": asdict(rfit)},
        "E": {"model": settings.QA_MODEL, "fit": asdict(efit)},
        "thresholds": {"TAU_REL": r, "TAU_ANS": e, "SIM_MIN": sim},
    }
    payload = json.dumps(data, indent=2) + "\n"
    PATH.write_text(payload)
    (ROOT / "results/calibration.json").write_text(
        json.dumps({**data, **diagnostics(lines)}, indent=2) + "\n"
    )
    report = "\n".join(lines) + "\n"
    (ROOT / "results/calibration.md").write_text(report)
    logging.getLogger(__name__).info("\n%s", report)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    with measure_mps():
        main()
