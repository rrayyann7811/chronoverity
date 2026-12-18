# Handwritten evaluation

Classifier-only and full-hybrid use v2. Classifier-v1-only uses the archived text-only model.

48 questions. Hybrid threshold 0.95. Intervals use 1,000 bootstrap resamples with seed 42.

| Configuration | Accuracy (95% CI) | Macro-F1 (95% CI) | Abstention P | Abstention R | Mean ms | Errors |
|---|---|---|---:|---:|---:|---:|
| vanilla | 0.333 (0.208–0.459) | 0.222 (0.191–0.248) | 1.000 | 0.500 | 80.7 | 32 |
| +temporal | 0.625 (0.479–0.750) | 0.555 (0.491–0.600) | 1.000 | 0.500 | 81.0 | 18 |
| +authority+conflict | 0.667 (0.542–0.792) | 0.605 (0.488–0.692) | 0.667 | 0.500 | 282.1 | 16 |
| full-rules | 0.750 (0.625–0.854) | 0.743 (0.619–0.844) | 0.700 | 0.875 | 282.5 | 12 |
| classifier-v1-only | 0.458 (0.312–0.604) | 0.409 (0.285–0.510) | 0.533 | 1.000 | 388.5 | 26 |
| classifier-only | 0.667 (0.521–0.792) | 0.662 (0.492–0.784) | 0.619 | 0.812 | 385.4 | 16 |
| full-hybrid | 0.792 (0.667–0.896) | 0.794 (0.663–0.893) | 0.737 | 0.875 | 385.4 | 10 |

Times include shared retrieval and configuration-specific computation with warm models. Generation, verification and probes are excluded. Before full scoring, relevance proxies answerability. Conflict detection uses QA spans without an answerability score or type guard.

## Shortcut probes

Cells show target predictions / total (correct changes from the original in parentheses). Targets are CURRENT except for value_removed (INSUFFICIENT). Low authority is an unedited control.

| Probe | M6.2 archived | Text edited, signals unchanged | QA and conflicts recomputed |
|---|---:|---:|---:|
| identical_values | 1/185 (0) | 1/185 (0) | 4/185 (3) |
| value_removed | 19/63 (1) | 14/63 (0) | 14/63 (1) |
| low_authority | 66/72 | 66/72 | 66/72 |

The archived exporter reran retrieval on edited corpora. The paired comparison holds the original retrieval, selection and relevance fixed. Both arms share the edited QA passages. Only the second refreshes answerability and conflict signals.

## Full-hybrid generation

16 uncached requests require a budget of 24. Preflight x-ratelimit-remaining-requests = 99.

Containment requires all case-insensitive target substrings on rows with targets. Citation validity counts factual sentences with an in-range citation after repair. Support and fallback rates cover verified answers.

- answered = 39
- targets = 40
- answer_contains_accuracy = 0.825
- citation_validity = 0.9469026548672567
- mean_support_rate = 0.872079772079772
- fallback_rate = 0.07692307692307693

## Per-class F1

| Configuration | CURRENT | OUTDATED | PERIOD_SPECIFIC | CONTESTED | INSUFFICIENT | UNSUPPORTED |
|---|---:|---:|---:|---:|---:|---:|
| vanilla | 0.333 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 |
| +temporal | 0.471 | 0.857 | 1.000 | 0.000 | 0.000 | 1.000 |
| +authority+conflict | 0.571 | 0.857 | 1.000 | 0.400 | 0.000 | 0.800 |
| full-rules | 0.600 | 0.857 | 1.000 | 0.400 | 0.600 | 1.000 |
| classifier-v1-only | 0.167 | 0.222 | 0.875 | 0.769 | 0.421 | 0.000 |
| classifier-only | 0.571 | 0.667 | 0.778 | 0.667 | 0.588 | 0.700 |
| full-hybrid | 0.632 | 0.857 | 1.000 | 0.667 | 0.667 | 0.941 |

## Confusion matrices

Rows are expected labels. Columns are predicted labels.

### vanilla

| Expected | CURRENT | OUTDATED | PERIOD_SPECIFIC | CONTESTED | INSUFFICIENT | UNSUPPORTED |
|---|---:|---:|---:|---:|---:|---:|
| CURRENT | 8 | 0 | 0 | 0 | 0 | 0 |
| OUTDATED | 8 | 0 | 0 | 0 | 0 | 0 |
| PERIOD_SPECIFIC | 8 | 0 | 0 | 0 | 0 | 0 |
| CONTESTED | 8 | 0 | 0 | 0 | 0 | 0 |
| INSUFFICIENT | 8 | 0 | 0 | 0 | 0 | 0 |
| UNSUPPORTED | 0 | 0 | 0 | 0 | 0 | 8 |

### +temporal

| Expected | CURRENT | OUTDATED | PERIOD_SPECIFIC | CONTESTED | INSUFFICIENT | UNSUPPORTED |
|---|---:|---:|---:|---:|---:|---:|
| CURRENT | 8 | 0 | 0 | 0 | 0 | 0 |
| OUTDATED | 2 | 6 | 0 | 0 | 0 | 0 |
| PERIOD_SPECIFIC | 0 | 0 | 8 | 0 | 0 | 0 |
| CONTESTED | 8 | 0 | 0 | 0 | 0 | 0 |
| INSUFFICIENT | 8 | 0 | 0 | 0 | 0 | 0 |
| UNSUPPORTED | 0 | 0 | 0 | 0 | 0 | 8 |

### +authority+conflict

| Expected | CURRENT | OUTDATED | PERIOD_SPECIFIC | CONTESTED | INSUFFICIENT | UNSUPPORTED |
|---|---:|---:|---:|---:|---:|---:|
| CURRENT | 8 | 0 | 0 | 0 | 0 | 0 |
| OUTDATED | 2 | 6 | 0 | 0 | 0 | 0 |
| PERIOD_SPECIFIC | 0 | 0 | 8 | 0 | 0 | 0 |
| CONTESTED | 2 | 0 | 0 | 2 | 0 | 4 |
| INSUFFICIENT | 8 | 0 | 0 | 0 | 0 | 0 |
| UNSUPPORTED | 0 | 0 | 0 | 0 | 0 | 8 |

### full-rules

| Expected | CURRENT | OUTDATED | PERIOD_SPECIFIC | CONTESTED | INSUFFICIENT | UNSUPPORTED |
|---|---:|---:|---:|---:|---:|---:|
| CURRENT | 6 | 0 | 0 | 0 | 2 | 0 |
| OUTDATED | 1 | 6 | 0 | 0 | 1 | 0 |
| PERIOD_SPECIFIC | 0 | 0 | 8 | 0 | 0 | 0 |
| CONTESTED | 3 | 0 | 0 | 2 | 3 | 0 |
| INSUFFICIENT | 2 | 0 | 0 | 0 | 6 | 0 |
| UNSUPPORTED | 0 | 0 | 0 | 0 | 0 | 8 |

### classifier-v1-only

| Expected | CURRENT | OUTDATED | PERIOD_SPECIFIC | CONTESTED | INSUFFICIENT | UNSUPPORTED |
|---|---:|---:|---:|---:|---:|---:|
| CURRENT | 1 | 0 | 0 | 0 | 7 | 0 |
| OUTDATED | 3 | 1 | 1 | 0 | 3 | 0 |
| PERIOD_SPECIFIC | 0 | 0 | 7 | 0 | 1 | 0 |
| CONTESTED | 0 | 0 | 0 | 5 | 3 | 0 |
| INSUFFICIENT | 0 | 0 | 0 | 0 | 8 | 0 |
| UNSUPPORTED | 0 | 0 | 0 | 0 | 8 | 0 |

### classifier-only

| Expected | CURRENT | OUTDATED | PERIOD_SPECIFIC | CONTESTED | INSUFFICIENT | UNSUPPORTED |
|---|---:|---:|---:|---:|---:|---:|
| CURRENT | 4 | 0 | 0 | 0 | 2 | 2 |
| OUTDATED | 0 | 4 | 1 | 2 | 1 | 0 |
| PERIOD_SPECIFIC | 1 | 0 | 7 | 0 | 0 | 0 |
| CONTESTED | 0 | 0 | 0 | 5 | 0 | 3 |
| INSUFFICIENT | 1 | 0 | 2 | 0 | 5 | 0 |
| UNSUPPORTED | 0 | 0 | 0 | 0 | 1 | 7 |

### full-hybrid

| Expected | CURRENT | OUTDATED | PERIOD_SPECIFIC | CONTESTED | INSUFFICIENT | UNSUPPORTED |
|---|---:|---:|---:|---:|---:|---:|
| CURRENT | 6 | 0 | 0 | 0 | 2 | 0 |
| OUTDATED | 1 | 6 | 0 | 0 | 1 | 0 |
| PERIOD_SPECIFIC | 0 | 0 | 8 | 0 | 0 | 0 |
| CONTESTED | 2 | 0 | 0 | 4 | 1 | 1 |
| INSUFFICIENT | 2 | 0 | 0 | 0 | 6 | 0 |
| UNSUPPORTED | 0 | 0 | 0 | 0 | 0 | 8 |
