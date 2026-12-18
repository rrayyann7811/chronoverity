"""Frozen seven-way handwritten test evaluation (§10.5)."""

import argparse
import json
import logging
from copy import copy
from datetime import date
from statistics import mean
from time import perf_counter
from typing import Any

from app.config import ROOT, get_settings
from app.conflict.detector import detect
from app.conflict.nli import get_nli
from app.device import resolve_device
from app.features.answerability import get_qa
from app.features.authority import authority
from app.retrieval.candidate import Candidate
from app.retrieval.reranker import get_reranker
from app.retrieval.retriever import get_retriever
from app.schemas import AnswerStatus as Status
from app.schemas import TemporalScope
from app.scoring.scorer import as_evidence, load_weights, preliminary, score
from app.status.classifier import StatusClassifier, cached, get_classifier
from app.status.decide import combine
from app.status.features import build_classifier_input
from app.status.rules import apply_status, expired_sources
from app.temporal.scope import content_query, parse_scope
from app.text import model_text

from training.eval_generation import fill_generation, summarize
from training.eval_metrics import CONFIDENCE, LABELS, RESAMPLES, metrics
from training.probes import comparison, probes

OUT = ROOT / "results"
MODES = (
    "vanilla",
    "+temporal",
    "+authority+conflict",
    "full-rules",
    "classifier-v1-only",
    "classifier-only",
    "full-hybrid",
)
Row = dict[str, Any]


def baseline(
    mode: str, items: list[Candidate], query: str, scope: TemporalScope
) -> tuple[Status, list[str]]:
    """§10.5. Without E, relevance alone proxies answerability. QA only extracts conflict spans."""
    cfg = get_settings()
    if mode == "vanilla":
        ranked = sorted(items, key=lambda x: -x.R)
        status = (
            Status.CURRENT
            if ranked and ranked[0].R >= cfg.TAU_REL
            else Status.UNSUPPORTED
        )
        return status, [x.document.doc_id for x in ranked[:3]]
    candidates = [copy(i) for i in items]
    w = load_weights()
    w["delta"] = 0.0
    conflicts = []
    for item in candidates:
        item.E = float(item.R >= cfg.TAU_REL)
    if mode == "+authority+conflict":
        answers = get_qa().answer(query, [model_text(i.chunk) for i in candidates])
        for item, answer in zip(candidates, answers, strict=True):
            item.A = authority(item.document.source_type, item.document.authority)
            item.answer_span = answer.answer_span
            item.answer_sentence = answer.answer_sentence
            item.preliminary = preliminary(item, w)
        conflicts = detect(candidates, cfg.THETA_CONTRA, cfg.AUTHORITY_MARGIN)
    entries = sorted([as_evidence(i, w) for i in candidates], key=lambda e: -e.scores.S)
    kept = [e for e in entries if not e.set_aside_reason][:6]
    aside = [e for e in entries if e.set_aside_reason]
    # This ablation cannot abstain for missing detail. Preserve temporal precedence.
    if not any(e.scores.E for e in kept) and not (
        scope.kind == "implicit_now"
        and any(e.validity_state == "expired" and e.scores.E for e in aside)
    ):
        for e in kept:
            e.scores.E = 1.0
    decision, selected, _ = apply_status(scope, kept, aside, conflicts)
    status = (
        Status.CURRENT if decision.status == Status.INSUFFICIENT else decision.status
    )
    return status, [e.doc_id for e in selected[:3]]


def evaluate_row(row: Row, model: StatusClassifier, v1: StatusClassifier) -> Row:
    """§10.5. Attribute shared retrieval and scoring time to each configuration once."""
    start = perf_counter()
    q = row["question"]
    scope = parse_scope(q, date.fromisoformat(row["as_of"]))
    query = content_query(q, scope)
    stages = {}
    items = get_retriever().retrieve(q, scope, stages)
    shared = (perf_counter() - start) * 1000
    statuses = {}
    docs = {}
    times = {}
    for name in MODES[:3]:
        start = perf_counter()
        statuses[name], docs[name] = baseline(name, items, query, scope)
        times[name] = shared + (perf_counter() - start) * 1000
    times["vanilla"] -= stages["partition"] + stages["temporal_score"]
    start = perf_counter()
    e, a, c, _ = score(q, scope, items)
    full = shared + (perf_counter() - start) * 1000
    start = perf_counter()
    rule, _, _ = apply_status(scope, e, a, c)
    times["full-rules"] = full + (perf_counter() - start) * 1000
    start = perf_counter()
    previous = v1.predict(build_classifier_input(q, scope, e, a, c, legacy=True))
    times["classifier-v1-only"] = full + (perf_counter() - start) * 1000
    start = perf_counter()
    prediction = model.predict(build_classifier_input(q, scope, e, a, c))
    infer = (perf_counter() - start) * 1000
    times["classifier-only"] = full + infer
    start = perf_counter()
    hybrid = combine(
        rule, prediction, "hybrid", get_settings().CLASSIFIER_MIN_CONFIDENCE
    )
    times["full-hybrid"] = times["full-rules"] + infer + (perf_counter() - start) * 1000
    statuses.update(
        {
            "full-rules": rule.status,
            "classifier-v1-only": previous[0],
            "classifier-only": prediction[0],
            "full-hybrid": hybrid.status,
        }
    )
    for name in MODES[3:]:
        sources = expired_sources(a)[0] if statuses[name] == Status.OUTDATED else e
        docs[name] = [item.doc_id for item in sources[:3]]
    result = {
        "id": row["id"],
        "question": q,
        "expected": row["expected_status"],
        "statuses": statuses,
        "docs": docs,
        "probabilities": prediction[1],
        "v1_probabilities": previous[1],
        "times": times,
    }
    result["request"] = (
        row,
        scope,
        hybrid.status,
        expired_sources(a)[0] if hybrid.status == Status.OUTDATED else e,
    )
    return result


def errors(rows: list[Row]) -> str:
    lines = [
        "# Handwritten test errors",
        "",
        "Probabilities follow " + " / ".join(LABELS) + ".",
        "",
    ]
    for row in rows:
        s = row["statuses"]
        failed = [n for n in MODES if s[n] != row["expected"]]
        if not failed:
            continue
        probs = " / ".join(f"{row['probabilities'][label]:.6f}" for label in LABELS)
        probs_v1 = " / ".join(
            f"{row['v1_probabilities'][label]:.6f}" for label in LABELS
        )
        lines.extend(
            [
                f"## {row['id']} — {row['question']}",
                "",
                f"Expected {row['expected']}. Rules {s['full-rules'].value}. Classifier {s['classifier-only'].value}.",
                f"V2 probabilities {probs}",
                f"V1 {s['classifier-v1-only'].value}. Probabilities {probs_v1}",
                "",
                "| Configuration | Prediction | Top document IDs |",
                "|---|---|---|",
            ]
        )
        lines.extend(
            f"| {n} | {s[n].value} | {', '.join(row['docs'][n]) or '—'} |"
            for n in failed
        )
        lines.append("")
    return "\n".join(lines)


def markdown(report: Row) -> str:
    lines = [
        "# Handwritten evaluation",
        "",
        "Classifier-only and full-hybrid use v2. Classifier-v1-only uses the archived text-only model.",
        "",
        f"{report['questions']} questions. Hybrid threshold {report['threshold']:.2f}. Intervals use 1,000 bootstrap resamples with seed 42.",
        "",
        "| Configuration | Accuracy (95% CI) | Macro-F1 (95% CI) | Abstention P | Abstention R | Mean ms | Errors |",
        "|---|---|---|---:|---:|---:|---:|",
    ]
    for name, m in report["configurations"].items():
        cells = [
            f"{m[k]:.3f} ({m[k + '_ci'][0]:.3f}–{m[k + '_ci'][1]:.3f})"
            for k in ("accuracy", "macro_f1")
        ]
        lines.append(
            f"| {name} | {' | '.join(cells)} | {m['abstention_precision']:.3f} | {m['abstention_recall']:.3f} | {m['mean_latency_ms']:.1f} | {m['errors']} |"
        )
    lines.extend(
        [
            "",
            "Times include shared retrieval and configuration-specific computation with warm models. Generation, verification and probes are excluded. Before full scoring, relevance proxies answerability. Conflict detection uses QA spans without an answerability score or type guard.",
            "",
            "## Shortcut probes",
            "",
        ]
    )
    lines.extend(
        [
            "Cells show target predictions / total (correct changes from the original in parentheses). Targets are CURRENT except for value_removed (INSUFFICIENT). Low authority is an unedited control.",
            "",
            "| Probe | M6.2 archived | Text edited, signals unchanged | QA and conflicts recomputed |",
            "|---|---:|---:|---:|",
        ]
    )
    for kind, probe in report["probes"].items():
        cells = [kind]
        for result in [
            probe,
            *(report["paired_probes"][arm][kind] for arm in ("frozen", "fresh")),
        ]:
            count = f"{result['correct']}/{result['total']}"
            if kind != "low_authority":
                count += f" ({result['correct_changes']})"
            cells.append(count)
        lines.append("| " + " | ".join(cells) + " |")
    lines.extend(
        [
            "",
            "The archived exporter reran retrieval on edited corpora. The paired comparison holds the original retrieval, selection and relevance fixed. Both arms share the edited QA passages. Only the second refreshes answerability and conflict signals.",
        ]
    )
    lines.extend(["", "## Full-hybrid generation", "", report["generation_note"]])
    if report.get("generation"):
        lines.extend(
            [
                "",
                "Containment requires all case-insensitive target substrings on rows with targets. Citation validity counts factual sentences with an in-range citation after repair. Support and fallback rates cover verified answers.",
                "",
            ]
        )
        lines.extend(
            f"- {key} = {value}" for key, value in report["generation"].items()
        )
    lines.extend(
        [
            "",
            "## Per-class F1",
            "",
            "| Configuration | " + " | ".join(LABELS) + " |",
            "|---|" + "---:|" * 6,
        ]
    )
    for name, m in report["configurations"].items():
        lines.append(
            f"| {name} | "
            + " | ".join(f"{m['per_class_f1'][label]:.3f}" for label in LABELS)
            + " |"
        )
    lines.extend(
        [
            "",
            "## Confusion matrices",
            "",
            "Rows are expected labels. Columns are predicted labels.",
        ]
    )
    for name, m in report["configurations"].items():
        lines.extend(
            [
                "",
                f"### {name}",
                "",
                "| Expected | " + " | ".join(LABELS) + " |",
                "|---|" + "---:|" * 6,
            ]
        )
        for label, counts in zip(LABELS, m["confusion_matrix"], strict=True):
            lines.append(f"| {label} | " + " | ".join(map(str, counts)) + " |")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--llm", action="store_true")
    group.add_argument(
        "--cache-only",
        action="store_true",
        help="Recover complete answers offline after interruption",
    )
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    model = get_classifier()
    if not model:
        raise SystemExit("Install classifier v2 before evaluating all seven modes.")
    path = ROOT / "models/status-classifier-v1"
    if not (path / "config.json").exists():
        raise SystemExit("Missing comparison model in models/status-classifier-v1")
    v1 = cached(path, resolve_device(get_settings().DEVICE))
    get_retriever()
    get_qa()
    get_nli()
    get_reranker()
    rows = []
    for line in (ROOT / "data/eval/handwritten.jsonl").read_text().splitlines():
        rows.append(evaluate_row(json.loads(line), model, v1))
    requested = args.llm or args.cache_only
    note = fill_generation(rows, args.llm) if requested else "Disabled by default."
    logging.getLogger(__name__).info("%s", note)
    missing = [r["id"] for r in rows if requested and "generation" not in r]
    if missing:
        note += f" **Partial generation metrics.** Excluded {len(missing)} incomplete questions ({', '.join(missing)}). Status metrics cover all questions."
    configs = {}
    for name in MODES:
        m = metrics([r["expected"] for r in rows], [r["statuses"][name] for r in rows])
        m["mean_latency_ms"] = mean(r["times"][name] for r in rows)
        configs[name] = m
    report = {
        "questions": len(rows),
        "bootstrap": {"resamples": RESAMPLES, "confidence": CONFIDENCE},
        "status_mode": get_settings().STATUS_MODE,
        "threshold": get_settings().CLASSIFIER_MIN_CONFIDENCE,
        "labels": LABELS,
        "configurations": configs,
        "probes": probes(model),
        "paired_probes": comparison(model),
        "generation_note": note,
        "generation_missing_ids": missing,
        "generation": summarize([r["generation"] for r in rows if "generation" in r])
        if requested and any("generation" in r for r in rows)
        else None,
    }
    (OUT / "probe_comparison.json").write_text(
        json.dumps(report["paired_probes"], indent=2) + "\n"
    )
    (OUT / "eval_latest.json").write_text(json.dumps(report, indent=2) + "\n")
    (OUT / "eval_latest.md").write_text(markdown(report))
    (OUT / "error_analysis.md").write_text(errors(rows))


if __name__ == "__main__":
    main()
