# ChronoVerity architecture

A question can match an old notice perfectly. ChronoVerity keeps that notice available for a historical answer while recording why it was excluded from the current answer. The [pipeline diagram](../README.md#how-it-works) follows this distinction through generation.

## Module map and data flow

Paths below are relative to [backend/app](../backend/app).

| Stage | Modules | Data passed forward |
|---|---|---|
| Ingest | `ingestion/loader.py`, `chunker.py`, `indexer.py`, `db/` | Markdown and front matter become document and chunk records in SQLite. Chroma holds dense vectors. A BM25 file maps lexical results to the same chunk IDs. |
| Scope | `temporal/scope.py`, `text.py` | Explicit question dates outrank the request date and today. The original scope survives alongside a content query stripped of temporal phrases. |
| Search | `retrieval/` | BM25 and prefixed BGE queries produce ranked lists. Reciprocal rank fusion adds inverse offset ranks. MiniLM reranks the leading candidates. |
| Partition | `temporal/validity.py`, `features/` | A point requires inclusive containment. A range requires overlap. A successor must cover the entire scope to displace a predecessor. Unknown starts retain uncertainty. |
| Compare | `conflict/`, `scoring/` | Candidates carry answer spans, scores and exclusion reasons. Pairwise conflicts record sentences, contradiction probability, resolution and winner. |
| Decide | `status/features.py`, `rules.py`, `classifier.py`, `decide.py` | A pre-decision evidence snapshot feeds the classifier. Rules and classifier predictions remain separately visible. |
| Answer | `generation/`, `verification/`, `pipeline.py` | Provider output becomes cited sentences, claim checks, retry information and a trace. |
| Display | [frontend/app](../frontend/app), [components](../frontend/components) | Ask exposes evidence, timelines, scores and decisions. Knowledge follows version links. Evaluation reads saved experiments. About explains the pipeline. |

## HTTP contract

FastAPI mounts the following paths under `/api`. [Pydantic schemas](../backend/app/schemas.py) and [TypeScript types](../frontend/lib/types.ts) describe the same wire format.

| Method and path | Contract |
|---|---|
| POST `/ask` | Send `question` and optionally `as_of`, `top_k`, `debug`. Receive answer, status, decision, temporal scope, numbered evidence, set-aside passages, conflicts and nullable verification. Disabling debug omits trace. |
| GET `/health`, `/meta` | Read index readiness and provider configuration, then models, weights, thresholds and classifier load state. No credentials are returned. |
| POST `/ingest` | Rebuild local indexes and return document and chunk counts. |
| GET `/documents`, `/documents/{doc_id}`, `/topics/{topic}/timeline` | Filter summaries by topic, read a document body or follow chronological versions. |
| GET `/examples`, `/eval/latest`, `/eval/{name}` | Load dated questions or an allowlisted saved report. Missing and unknown reports return a not-found response. |
| POST `/debug/retrieve`, `/debug/score` | Inspect scope, stripped query and candidate partition, then evidence, conflicts, QA rejection reasons and timings. |

## Scoring and calibration

`S(q,d) = αR + βT + γA + δE − λC`. The [fitted weights](../backend/app/scoring/weights.json) give a convex combination of the positive terms before the conflict penalty.

- **R** is the logistic probability from reranker logit and dense cosine. Disabling reranking uses min-max normalized fusion instead.
- **T** is unity for valid evidence. Otherwise use `exp(−gap_days / TAU_DAYS)` with distance to the validity interval, or absolute publication distance for unknown starts.
- **A** follows the issuer's source tier unless the document supplies an authority override.
- **E** uses a logistic fit to the best extractive span score minus the null score. A date answer needs a date or year. A numeric answer needs a digit. A mismatch zeros the score.
- **C** is the largest unresolved contradiction probability involving this chunk, or zero. Only leading kept candidates passing relevance and answerability qualify. Require different documents and normalized spans, overlapping intervals and similar answer sentences. Take the larger directional NLI contradiction probability. Resolve by supersession, authority margin, then later publication within the same issuer. Move resolved losers aside.

[Calibration](../results/calibration.json) compares plain and class-balanced logistic fits. Answerable gold pairs are positives. Relevance treats all other pairs as negatives. QA uses non-gold candidates for answerable queries and gold examples with missing detail as negatives. Select thresholds by balanced accuracy with the QA type guard. Compare unguarded Brier loss against raw sigmoid and retain the plain fit when it improves calibration within the allowed balanced-accuracy tolerance. The reported calibration losses are in-sample.

## Decision and verification

Rules stop at the first match, in table order.

| Condition | Result |
|---|---|
| No relevant selected or set-aside passage | UNSUPPORTED, skip generation and verification |
| Implicit present, no usable kept answer, relevant expired answer exists | OUTDATED, promote the latest expired citations |
| Unresolved pair among selected passages | CONTESTED, preserve both positions |
| No selected passage clears answerability | INSUFFICIENT, state the missing detail |
| Explicit scope excludes today or leading evidence has a finite end | PERIOD_SPECIFIC, give the window |
| Otherwise | CURRENT, cite applicable evidence |

Hybrid preserves the rules' unsupported verdict. Otherwise it accepts the classifier only at or above the [validation cutoff](../results/hybrid_tuning.json). Missing weights fall back to rules. When the result is outdated, expired citations keep their validity state but lose their exclusion reason.

The verifier strips markers and checks factual sentences against contiguous windows of each cited source, including a separate metadata premise for issuer, publication and validity. It searches all evidence for an uncited claim and repairs supported citations. Meta statements are excluded from the factual denominator. Low support triggers a stricter retry. A second failure returns verified extracts for display with failure still recorded.

## Training and evaluation boundaries

[The synthetic builder](../training/build_classifier_data.py) indexes each fictional organisation independently. Designed timelines determine labels. Real retrieval through scoring must recover all gold documents in kept or set-aside results. Rule agreement is audited separately. Reserve one organisation for validation and hold out complete fact groups within the others for the in-domain test.

The [shared serializer](../backend/app/status/features.py) includes scope, passages, dates, source, authority, coarse relevance and answerability buckets and conflict signals. It excludes raw ranking scores and decisions. [Colab training](../training/README.md) fine-tunes DeBERTa with warmup and early stopping on validation macro-F1. The Hub snapshot contains the tokenizer, label map and inference weights.

| Split | Decision it supports |
|---|---|
| `retrieval_val.jsonl` | Fit relevance and QA calibration, select cutoffs and maximize answerable gold-document MRR with a preference for weights near defaults. |
| `similarity_val.jsonl` plus retrieval validation | Separate designed pairs from cross-topic controls for the cosine guard only. |
| Synthetic validation | Choose the classifier checkpoint. Synthetic test and paired probes audit generalization. |
| `status_val.jsonl` | Sweep hybrid confidence for macro-F1. Prefer higher confidence on ties and require a gain over full rules. |
| `handwritten.jsonl` | Frozen test only. Never tune models, weights, thresholds or hybrid selection here. |

[Evaluation](../training/evaluate.py) compares relevance alone, temporal filtering, authority and conflict handling, full rules, classifier variants and hybrid. Bootstrap resampling estimates uncertainty for status accuracy and macro-F1. Confusion matrices and abstention metrics expose error types. Latency excludes generation. Optional hybrid generation uses cached responses before checking provider budget and records partial coverage. See the [generated tables](../README.md#results) and [error analysis](../results/error_analysis.md).

## Design decisions

| Observation | Change | Evidence |
|---|---|---|
| Raw model scores had uneven probability calibration. | Fit relevance and QA separately and compare Brier loss. | [Calibration fits](../results/calibration.json) |
| Dates in notice headers and list markers could become answer spans. | Keep raw display text, clean model input, preserve heading boundaries and prevent spans crossing lines. | [Snippets and extracted spans](../results/demo_mock_outdated.json) |
| Scholarship prose explains the process without giving a cutoff. | Require an answer of the expected type before accepting a span. | [Scholarship status check](../results/status_check.md) |
| Adjacent policy versions can disagree without being simultaneously valid. | Require interval overlap before conflict detection. | [Version retrieval examples](../results/retrieval_debug.md) and [guard calibration](../results/calibration.md) |
| A historical year can shift retrieval toward incidental dates. | Separate time parsing from the content query used by search and QA. | [Dated demo outcomes](../results/demo_check.md) |
| Reasoning can consume the response budget and repeated calls can hit provider limits. | Budget reasoning and answer tokens together, rate-limit requests and tokens, retry transient errors and cache completed answers. | [Provider attempts](../results/demo_real_attempts.jsonl) and [budget preflight](../results/eval_latest.json) |
| A larger reranker improved retrieval but exceeded the local model allowance on the target MacBook Air with eight gigabytes of shared memory. | Retain MiniLM to fit the shared-memory budget. | [Measured memory and retrieval](../results/reranker_comparison.md) |
| The original classifier scored well on templates but transferred poorly. | Move from v1 to v2 with pipeline-generated examples, hard negatives and organisation-level validation. Agreeing duplicates still fool the classifier even after recomputing signals. | [Ablations](../results/eval_latest.json) and [paired probes](../results/probe_comparison.json) |

Demo traces illustrate behavior. Only controlled comparisons support claims about the size of an improvement.
