# Handwritten evaluation

48 questions. Hybrid threshold 0.95. Intervals use 1,000 bootstrap resamples with seed 42.

| Configuration | Accuracy (95% CI) | Macro-F1 (95% CI) | Abstention P | Abstention R | Mean ms | Errors |
|---|---|---|---:|---:|---:|---:|
| vanilla | 0.333 (0.208–0.459) | 0.222 (0.191–0.248) | 1.000 | 0.500 | 83.1 | 32 |
| +temporal | 0.625 (0.479–0.750) | 0.555 (0.491–0.600) | 1.000 | 0.500 | 83.3 | 18 |
| +authority+conflict | 0.667 (0.542–0.792) | 0.605 (0.488–0.692) | 0.667 | 0.500 | 287.6 | 16 |
| full-rules | 0.750 (0.625–0.854) | 0.743 (0.619–0.844) | 0.700 | 0.875 | 280.1 | 12 |
| classifier-only | 0.458 (0.312–0.604) | 0.409 (0.285–0.510) | 0.533 | 1.000 | 385.3 | 26 |
| full-hybrid | 0.750 (0.625–0.854) | 0.743 (0.619–0.844) | 0.700 | 0.875 | 385.4 | 12 |

Times include shared retrieval and configuration-specific computation with warm models. Generation, verification and probes are excluded. Before full scoring, relevance proxies answerability. Conflict detection uses QA spans without an answerability score or type guard.

## Shortcut probes

- CONTESTED (equal values → any other label) — 0/100 correct changes.
- CURRENT (value removed → INSUFFICIENT) — 100/100 correct changes.

## Full-hybrid generation

The single live run began with 73 remaining requests. Groq disconnected after 25 successful completions. Status latencies are from the original no-LLM run. Offline replay of cached answers only. **Partial generation metrics.** Excluded 16 incomplete questions (q025, q026, q027, q028, q029, q030, q031, q032, q033, q034, q035, q036, q037, q038, q039, q040). Status metrics cover all questions. Only CURRENT, OUTDATED and PERIOD_SPECIFIC targets were recovered. These rates cannot represent CONTESTED or INSUFFICIENT.

Containment requires all case-insensitive target substrings on rows with targets. Citation validity counts factual sentences with an in-range citation after repair. Support and fallback rates cover verified answers.

- answered = 24
- targets = 24
- answer_contains_accuracy = 0.9166666666666666
- citation_validity = 0.9384615384615385
- mean_support_rate = 0.8638888888888889
- fallback_rate = 0.041666666666666664

## Per-class F1

| Configuration | CURRENT | OUTDATED | PERIOD_SPECIFIC | CONTESTED | INSUFFICIENT | UNSUPPORTED |
|---|---:|---:|---:|---:|---:|---:|
| vanilla | 0.333 | 0.000 | 0.000 | 0.000 | 0.000 | 1.000 |
| +temporal | 0.471 | 0.857 | 1.000 | 0.000 | 0.000 | 1.000 |
| +authority+conflict | 0.571 | 0.857 | 1.000 | 0.400 | 0.000 | 0.800 |
| full-rules | 0.600 | 0.857 | 1.000 | 0.400 | 0.600 | 1.000 |
| classifier-only | 0.167 | 0.222 | 0.875 | 0.769 | 0.421 | 0.000 |
| full-hybrid | 0.600 | 0.857 | 1.000 | 0.400 | 0.600 | 1.000 |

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

### classifier-only

| Expected | CURRENT | OUTDATED | PERIOD_SPECIFIC | CONTESTED | INSUFFICIENT | UNSUPPORTED |
|---|---:|---:|---:|---:|---:|---:|
| CURRENT | 1 | 0 | 0 | 0 | 7 | 0 |
| OUTDATED | 3 | 1 | 1 | 0 | 3 | 0 |
| PERIOD_SPECIFIC | 0 | 0 | 7 | 0 | 1 | 0 |
| CONTESTED | 0 | 0 | 0 | 5 | 3 | 0 |
| INSUFFICIENT | 0 | 0 | 0 | 0 | 8 | 0 |
| UNSUPPORTED | 0 | 0 | 0 | 0 | 8 | 0 |

### full-hybrid

| Expected | CURRENT | OUTDATED | PERIOD_SPECIFIC | CONTESTED | INSUFFICIENT | UNSUPPORTED |
|---|---:|---:|---:|---:|---:|---:|
| CURRENT | 6 | 0 | 0 | 0 | 2 | 0 |
| OUTDATED | 1 | 6 | 0 | 0 | 1 | 0 |
| PERIOD_SPECIFIC | 0 | 0 | 8 | 0 | 0 | 0 |
| CONTESTED | 3 | 0 | 0 | 2 | 3 | 0 |
| INSUFFICIENT | 2 | 0 | 0 | 0 | 6 | 0 |
| UNSUPPORTED | 0 | 0 | 0 | 0 | 0 | 8 |
