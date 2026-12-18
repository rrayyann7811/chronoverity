"""Render the README from archived reports without running evaluation."""

from training.release_results import ROOT, interval, report, synthetic

START = "<!-- results:start -->"
END = "<!-- results:end -->"


def render() -> str:
    evaluation = report("eval_latest")
    configs = evaluation["configurations"]
    confidence = evaluation["bootstrap"]["confidence"]
    tuning = report("hybrid_tuning")
    probe = report("probe_comparison")["fresh"]["identical_values"]
    generation = evaluation["generation"]
    lines = [
        (
            f"**Plain RAG {configs['vanilla']['accuracy']:.1%} → ChronoVerity {configs['full-hybrid']['accuracy']:.1%}** "
            f"answer-status accuracy on {evaluation['questions']} handwritten questions."
        ),
        "",
        f"### Ablations · {confidence:.0%} bootstrap intervals",
        "",
        "| Configuration | Accuracy | Macro-F1 | Abstention precision | Abstention recall |",
        "|---|---|---|---:|---:|",
    ]
    for name, row in configs.items():
        lines.append(
            f"| {name} | {interval(row)} | {interval(row, 'macro_f1')} | {row['abstention_precision']:.1%} | {row['abstention_recall']:.1%} |"
        )
    lines += [
        "",
        (
            f"Status validation selected a confidence threshold of {tuning['threshold']:.2f} "
            f"on {tuning['questions']} questions. Intervals above use {evaluation['bootstrap']['resamples']:,} resamples of the separate test set."
        ),
        "",
        "### Hybrid generation",
        "",
    ]
    if generation:
        lines += [
            "| Verified answers | Questions with targets | Expected text present | Valid citations | Mean claim support | Fallback rate |",
            "|---:|---:|---:|---:|---:|---:|",
            f"| {generation['answered']} | {generation['targets']} | {generation['answer_contains_accuracy']:.1%} | {generation['citation_validity']:.1%} | {generation['mean_support_rate']:.1%} | {generation['fallback_rate']:.1%} |",
            "",
            "Expected text counts questions with all required substrings. Citation validity checks in-range markers after repair. Support and fallback rates use answers sent to verification.",
        ]
        if evaluation.get("generation_missing_ids"):
            lines.append(
                f"Partial generation run with {len(evaluation['generation_missing_ids'])} incomplete questions excluded."
            )
    else:
        lines.append("Generation was disabled or unavailable for this run.")
    lines += [
        "",
        f"### Synthetic classifier accuracy · {confidence:.0%} Wilson intervals",
        "",
        "| Model | In-domain test | Validation | Validation split |",
        "|---|---|---|---|",
    ]
    for name, source, split in [
        ("v1", "classifier_training_metrics", "Held-out fact groups"),
        ("v2", "classifier_v2_training_metrics", "Held-out organisation"),
    ]:
        data = report(source)
        lines.append(
            f"| {name} | {synthetic(data['test'], confidence)} | {synthetic(data['val'], confidence)} | {split} |"
        )
    lines += [
        "",
        (
            f"The fictional corpus is small. With {evaluation['questions']} questions, hybrid and full-rules intervals overlap. "
            "The synthetic splits differ and examples share fact groups, so the intervals can understate uncertainty. "
            f"With recomputed signals, the classifier handled only {probe['correct']} of {probe['total']} agreeing-duplicate probes correctly. "
            "Rules exclude identical answer spans from conflict detection. A confident classifier can still override the rule verdict."
        ),
        "",
        (
            "Sources include the [evaluation](results/eval_latest.json), [validation sweep](results/hybrid_tuning.json), "
            "[original](results/classifier_training_metrics.json) and [revised](results/classifier_v2_training_metrics.json) training reports, "
            "and [paired probes](results/probe_comparison.json). Regenerate with `make readme-results`."
        ),
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    path = ROOT / "README.md"
    text = path.read_text()
    if (
        text.count(START) != 1
        or text.count(END) != 1
        or text.index(START) >= text.index(END)
    ):
        raise SystemExit("Expected one ordered pair of results markers")
    path.write_text(
        text.split(START)[0]
        + START
        + "\n\n"
        + render()
        + "\n\n"
        + END
        + text.split(END)[1]
    )
