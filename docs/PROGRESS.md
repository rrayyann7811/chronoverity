# Progress

## 2026-12-17 — M0 repository scaffold

Added the uv backend, §7 contracts, health endpoint, fixed attendance response,
Next.js JSON viewer, package placeholders, Make targets, Docker files and CI.
Setup, Ruff, ESLint, nine pytest cases, the production build and Compose
configuration validation passed. Checked health and submitted a question
through Chrome against both development servers. Container builds and hosted
CI remain unverified. Retrieval, scoring and model calls remain deferred.

## 2026-12-17 — M1 corpus, evaluation sets and ingestion

Added 26 fictional notices across 19 topics, 48 held-out questions (eight per
status), 32 validation queries and 12 examples. Added strict metadata loading,
sentence splitting, chunking, SQLite storage, BM25 JSON, persistent Chroma,
document and ingestion routes, and index readiness. The Ask endpoint stays mocked.

Repeated real BGE ingestion produced 26 chunks of 166–192 words. SQLite, BM25
and Chroma IDs matched, and all 384-dimensional vectors had unit norm. Ruff,
ESLint, Compose configuration validation and all 35 tests passed. Tests use a
deterministic embedder and temporary indexes. Rebuild locally with `make ingest`.

## 2026-12-17 — M2 retrieval and temporal validity

Added regex-first date parsing, range-aware supersession, temporal decay,
BM25 and BGE retrieval, RRF, MiniLM reranking, timings and the debug route.
Ask remains mocked. Updated the Groq endpoint, small model defaults, OpenAI
SDK, health flag, device selection and warmup. The supplied repository lacked
§§5.1–5.2, so §5 and §9 now record the selected models. The Linux-only CPU
index, database ignore pattern and pytest loop setting were already in place.

Torch reported `2.15.0 True` for version and MPS availability. Warmup, lint,
97 tests and the [32-query real validation run](../results/retrieval_check.md)
passed. Reranked recall at five was 1.0000 with zero gold documents set aside.
See [all three debug responses](../results/retrieval_debug.md). The historical
attendance match scored below TAU_REL despite ranking first among kept items.
Threshold tuning and status decisions remain outside M2.

## 2026-12-17 — M3 scoring and conflict resolution

Added content-query decomposition, shared source authority, windowed extractive
QA, bidirectional NLI, conflict resolution, ranking and POST /api/debug/score.
The existing Ask mock is unchanged. Updated the hardware and provider guidance,
model defaults, tokenizer dependencies and four-model warmup.

Warmup, lint and all 149 tests passed, including 15 validity cases. The
[calibration report](../results/calibration.md) uses only 52 validation queries.
Balanced accuracy was 0.9688 for TAU_REL (0.0007822239173) and 0.8162 for
TAU_ANS (2.939060637e-06). THETA_CONTRA remains 0.70. Unrelated sentences
can get high NLI scores even with the QA filter.

The [five scoring responses](../results/scoring_debug.md) include all 29
selected and 38 set-aside items. The handbook and official dress notice won
by authority. The two fee circulars remained unresolved. The 2021 query
selected the 75% rule. The scholarship span “cut-off” exceeded TAU_ANS
without specifying a CGPA, a limitation for future sufficiency checks.

## 2026-12-17 — M3.1 scoring fixes

Rebuilt 26 documents and 26 chunks with preserved line breaks. Cleaned model
inputs separately from snippets, fitted balanced relevance and QA regressions
on validation data, and guarded conflicts by answer type, score, interval
overlap and sentence similarity. Added eight mixed-topic validation controls.
The [calibration report](../results/calibration.md) records balanced accuracies
of 0.9722 for relevance and 0.8344 for answerability. Both unweighted Brier
scores increased. SIM_MIN separates three designed pairs from five controls.

Kept MiniLM after the [MPS comparison](../results/reranker_comparison.md).
BGE improved MRR but reached 2.388 GB with all four models. The
[six debug requests](../results/scoring_debug.md) reproduce the two authority
decisions, unresolved fees, scholarship rejection and both attendance windows.
The 2023 query retains both versions without a conflict. /api/ask remains a mock.

## 2026-12-17 — M4a providers, status rules, prompts and citations

Implemented cached OpenAI-compatible and Ollama clients, a deterministic
extractive mock, six ordered rules, expired evidence promotion, prompts and
citation checks. Unsupported requests bypass the provider. All examples already
had explicit dates, now required by the evaluation file test.

Selected plain logistic fits for both scores on validation data. Brier loss
fell from 0.0138481 to 0.0124935 for R and 0.0468268 to 0.0324135 for E
versus raw sigmoid. Balanced accuracy stayed within one percentage point of
the weighted fits. See [calibration](../results/calibration.md).

Lint and 223 tests passed. The [status check](../results/status_check.md)
matched all 12 examples with real retrieval and scoring, without LLM calls
or relevance rule changes. Provider HTTP tests used fakes. Verification,
pipeline assembly and replacing the mock /api/ask remain for M4b.

## 2026-12-17 — M4b verification and end-to-end /api/ask

Replaced the fixed response with the full pipeline. Claims now distinguish
factual and meta statements. Batched NLI checks one-to-three-sentence
windows and validity metadata. One strict retry precedes a verified
extractive fallback that retains passed=false. The trace measures nine stages
and is omitted for debug=false.

Initial mock answers combined policy text and metadata in a single claim,
which failed entailment on four questions. Splitting these claims restored
support without changing thresholds. The [demo](../results/demo_check.md)
matched 12/12 statuses with real retrieval, scoring and NLI plus MockLLM.
All ten verified answers scored 1.0 with no regeneration. The two unsupported
answers skipped generation. Lint, TypeScript and 240 tests passed, including
an HTTP cache test using a fake provider.

OPENAI_COMPAT_API_KEY and OPENAI_COMPAT_MODEL were unset. The real-provider
run and its two JSON outputs are pending configuration and make demo-check.

## 2026-12-17 — M5-0 real generation

Two uncached Groq demo runs used openai/gpt-oss-120b. The diagnostic run
failed with 19 length stops, 18 empty answers and 14 HTTP 429 responses.
One truncated answer passed the old entailment check. The attempt log
identifies the baseline by max_tokens 256 and the final run by 1024.

Added reasoning effort negotiation, rolling request and token limits,
prompt source selection, atomic instructions, Unicode normalization and
explicit failure for empty or truncated answers. The report separates
initial support from displayed support and flags extractive fallback.

The final make demo-check exited 0. Mock and real each matched 12/12 statuses.
All 10 real answers passed, with one successful scholarship retry, no
fallback and no 429s. Two unsupported questions skipped generation.
Passing does not guarantee complete citation coverage. The attendance
answer included uncited metadata and scored 0.75. The limiter waited
44 seconds during the run. make lint and make test passed (245 tests).

## 2026-12-17 — M5 citation repair, synthetic data and training kit

Uncited factual claims now gain a citation to their strongest premise at
entailment ≥ 0.5. The claim records citation_repaired. Unsupported claims
stay uncited. The API and TypeScript claim definitions match.

The shared pre-decision formatter uses four kept and two temporal sources,
with no learned scores or decisions. The seeded generator produced 6,000
examples across 1,000 fictional fact groups, with 1,000 examples per class.
Train, validation and test contain 4,800/600/600 rows in 800/100/100 groups.
Distractors stay within each split. The longest input measured 288 tokens
using the cached xsmall SentencePiece vocabulary. Only stats and the 60-row
sample are tracked. The Colab trainer checks the token budget again.

make fit-weights searched 1,716 settings on 32 answerable validation queries
with fixed post-conflict features. MRR improved from 0.984375 to 1.000000.
The closest qualifying weights were 0.30/0.10/0.20/0.40/0.30 in α/β/γ/δ/λ
order. See results/weights_fit.md. No handwritten questions were used.

make lint, make test (249 passed), TypeScript, make synthetic, make
colab-bundle and make fit-weights passed. LLM_PROVIDER=mock make demo-check
matched 12/12 before and after fitting. No real LLM calls. The new mock
report replaces the previous run summary, available in commit 8536f8c.

Verified all four archive members in dist/colab_bundle.zip (419,008 bytes)
and checked notebook Python syntax. Follow training/README.md to train
microsoft/deberta-v3-xsmall on Colab and unpack the result under
models/status-classifier/. GPU training and Hub publication were not run.
Classifier inference remains M6 work.

## 2026-12-17 — M6a classifier inference and validation

Installed the Colab export locally. make classifier-check matched all 600
synthetic labels and fp32 predictions on MPS fp16. make tune-hybrid sampled
1,321,189,376 peak MPS driver bytes with all five models loaded. On 36
status_val examples the best hybrid threshold was 0.95, tying rules at
0.864935 macro-F1. Selected hybrid under the predeclared tie policy.
Classifier-only uses argmax. Hybrid preserves rule-based UNSUPPORTED.
No handwritten scores were used for selection. Lint and 257 tests passed.

## 2026-12-17 — M6 evaluation and shortcut probes

make eval completed all six configurations on 48 handwritten questions.
Rules and hybrid both reached 0.750 accuracy and 0.743 macro-F1, with
12 errors each. Classifier-only made 26 errors despite synthetic parity.
Equalizing contested values changed 0/100 predictions correctly. Removing
current values changed 100/100 to INSUFFICIENT. No thresholds, rules,
prompts or datasets changed after seeing test results.

make eval ARGS=--llm ran once after the header showed 73 requests left.
Groq disconnected after 25 successful completions. No further live calls
were made. make eval ARGS=--cache-only recovered q001–q024, covering three
statuses. Containment was 22/24, citation validity 93.85%, mean support
86.39% and fallback 1/24. Generation for q025–q040 remains unevaluated.
The eight unsupported questions skip generation. The harness now switches
to cache-only recovery on provider errors and labels incomplete coverage.

Retained the original offline latency measurements and verified identical
status metrics and probes on replay. Confirmed the error counts in
results/error_analysis.md, JSON equality at GET /api/eval/latest and
404 for a missing report. make lint and make test passed (267 tests).

## 2026-12-18 — M6.1 classifier v2 data

Rules are the default. The validation grid recommends hybrid only for
a macro-F1 improvement of at least 0.02. Evaluation now replays cached
answers and retries before reserving 1.5 times the outstanding requests,
rounded up. A disconnect triggers a fresh cache pass and budget check.

make synthetic-v2 scored 5,184 questions on MPS with 32 documents per
organisation. The Neelvan, Rivat and Tulsi corpora supply training and
the in-domain test. Vayun is the validation organisation. All 5,184
original pipeline outputs were reused by make colab-bundle. Among 5,086
retained questions, 3,005 rule predictions matched the designed label
(59.08%). See data/synthetic_v2/stats.json for per-class agreement and
coverage. Low agreement for missing details is a training risk. The
filter requires document retrieval, not correct extraction or inclusion
in the shorter classifier input. The designed labels were preserved.

Train, validation and test have 3,453, 1,267 and 366 examples. Verified
pairwise group separation and the 512-token limit with the local tokenizer.
Validation probes include 185 same-value pairs, 63 targeted removals and
72 authority controls. The v2 ZIP contains four verified members (854,477
bytes). make lint and make test passed (282 tests). No LLM, classifier
training or held-out evaluation run was required. Train the new ZIP in
Colab before using classifier mode. The installed model is still v1.

### Two complete classifier inputs

**Equal amounts, a hard negative for CONTESTED** (neelvan-0720). Designed CURRENT, rules CURRENT.

```text
What is the standard fee for eye screening? | implicit_now range=open..open reference=2026-09-10
[1] state=valid source=official_circular A=0.85 valid=2024-01-01..open rel=very high ans=very high | The published eye screening schedule specifies Rs. 1500 as the standard fee. Neelvan Community Hospital, Pune Please note the advance notice period of 17 hours for eye screening. Under this schedule, eye screening carries a priority
[2] state=valid source=official_circular A=0.85 valid=2024-01-01..open rel=high ans=very high | Our office applies a basic charge of ₹1,500 to eye screening. Neelvan Community Hospital, Pune Applicants for eye screening should allow 11 days for the processing period. Applicants for eye screening should allow 2200 rupees
[3] state=valid source=official_policy A=0.90 valid=2026-06-01..2027-03-31 rel=mid ans=very low | For each dental imaging request, the standard fee is fixed at Rs. 1750. Neelvan Community Hospital, Pune Our office applies a processing period of 15 days to dental imaging. Applicants for dental imaging should allow Rs. 1500
[4] state=valid source=official_policy A=0.90 valid=2024-01-01..open rel=low ans=very low | The standard fee for vaccination appointment is 1250 rupees. Neelvan Community Hospital, Pune Applicants for vaccination appointment should allow 17 days for the processing time. Our office applies a priority surcharge of Rs.
[5] state=expired source=official_policy A=0.90 valid=2021-07-01..2024-06-30 rel=low ans=very low | The published pathology collection schedule specifies 3600 rupees as the standard fee. Neelvan Community Hospital, Pune Applicants for pathology collection should allow 12 days for the processing time. We set the pathology collection security deposit at
[6] state=expired source=official_policy A=0.90 valid=2021-07-01..2024-06-30 rel=very low ans=very low | For visitor accommodation, the standard fee comes to ₹3,750. Neelvan Community Hospital, Pune We set the visitor accommodation minimum notice at 4 hours. The cancellation fee for visitor accommodation is ₹3,350. The processing
```

**INSUFFICIENT with a missing standard fee** (neelvan-0864). Designed INSUFFICIENT, rules CURRENT.

```text
What is the standard fee for rehabilitation session? | implicit_now range=open..open reference=2026-12-15
[1] state=valid source=official_policy A=0.90 valid=2024-01-01..open rel=very high ans=very low | Ask the desk about the rehabilitation session express service fee. Neelvan Community Hospital, Pune The district office confirms the rehabilitation session cancellation charge individually. A separate order will determine the standard fee for rehabilitation session.
[2] state=valid source=official_policy A=0.90 valid=2023-07-01..open rel=low ans=high | For each physiotherapy request, the standard fee is fixed at ₹2,150. Neelvan Community Hospital, Pune Under this schedule, physiotherapy carries a express service fee of 700 rupees. Our office applies a security deposit of Rs. 3850
[3] state=valid source=official_policy A=0.90 valid=2023-07-01..open rel=very low ans=mid | The published medical record copy schedule specifies 2950 rupees as the standard fee. Neelvan Community Hospital, Pune Our office applies a refundable deposit of ₹2,700 to medical record copy. For each medical record copy request, the minimum notice
[4] state=valid source=official_policy A=0.90 valid=2024-01-01..open rel=low ans=low | Please note the standard fee of Rs. 1300 for prosthetic fitting. Neelvan Community Hospital, Pune The security deposit for prosthetic fitting is 1900 rupees. Under this schedule, prosthetic fitting carries a advance notice period of 10
[5] state=expired source=official_policy A=0.90 valid=2019-07-01..2023-06-30 rel=low ans=low | Please note the standard fee of 1900 rupees for physiotherapy. Neelvan Community Hospital, Pune For each physiotherapy request, the advance notice period is fixed at 10 hours. The processing time for physiotherapy is 6 days.
[6] state=expired source=official_policy A=0.90 valid=2021-07-01..2024-06-30 rel=very low ans=very low | For patient transport, the standard fee comes to Rs. 2550. Neelvan Community Hospital, Pune For patient transport, the cancellation charge comes to Rs. 2900. We set the patient transport security deposit at 2700 rupees. Under
```

## 2026-12-18 — M6.2 evaluation harness prepared, v2 export pending

Added a classifier-v1-only comparison using the original v1 text format
and context trimming on the same evidence as v2. The parity command
preserves the v1 training metrics and records the v2 training metrics
separately, with local accuracy for both precisions. make lint passed
and make test passed all 283 tests, including the fake-model comparison.

The trained status-classifier.zip was absent from Downloads. The existing
v1 installation and earlier result files are unchanged. Installation,
parity, validation, both evaluations and the final mode decision are
pending a verified v2 export. No LLM quota was used.

## 2026-12-18 — M6.2 evaluation completed

Verified 1,267 validation and 366 test examples in today's archive before
installing v2 and retaining v1 locally. Held-out organisation macro-F1 was
0.9248 and in-domain test macro-F1 was 0.9935. MPS fp16 and fp32 agreed
on all 366 predictions and matched training accuracy (364/366).

On 36 validation questions hybrid scored 0.915079 macro-F1 against 0.864935
for rules. The gain exceeded 0.02. Selected hybrid at 0.95 before testing.
Both evaluations reproduced the same seven status scores and probes.
Hybrid got 38/48 correct, rules 36, v2 alone 32 and v1 alone 22.
Correct changes remained rare for identical values (0/185) and missing
values (1/63). Low-authority contradictions yielded CURRENT in 66/72.

The single LLM run completed with 16 cache misses and 99 requests available.
Expected terms appeared in 33/40 answers with targets. Citation validity
was 94.69%, mean support 87.21% and fallback use 3/39. No results missing.
Lint and all 283 tests passed. No test-driven changes.

## 2026-12-18 — M7a archive desk and Ask

Added /api/meta with typed runtime settings and a lazy classifier cache check.
Replayed 320 validation probes on a temporary index. The M6.2 exporter
already used separately scored corpora, so the report keeps historical
counts and adds a matched frozen-signal control alongside refreshed QA
and conflict signals. Correct changes rose from 0 to 3 for identical
values and 0 to 1 for removed values. No training data or settings changed.

Built the responsive shell, persisted themes, service details, dated
shareable questions, example groups, verdicts, citations, verification
summary, evidence cards and decision probabilities. Five analysis tabs
are reserved for M7b. Knowledge and Evaluation pages are reserved for M8.
Added frontend CI checks and local mock-provider Playwright coverage.
Screenshots are in docs/images/m7a/ at 1440 and 390 pixels.
Lint, type-check, 285 backend tests, 11 Vitest tests, two Playwright tests and the production build passed.

## 2026-12-18 — M7b Ask analysis tabs

Implemented status-based default tabs and shareable tab selection. Added
a responsive SVG notice timeline with keyboard navigation to evidence,
a table alternative, weighted score bars, conflict comparisons, claim
verification and a stage waterfall with full response JSON exports.
Reused the M7a notice and citation UI. No new chart dependencies or API
changes. The timeline groups chunks by document and links to the first
selected chunk, preferring evidence over set-aside entries.

Lint, TypeScript, the production build, 285 backend tests and 21 Vitest
tests passed. Three Playwright scenarios passed against the mock provider,
including the two 2023 attendance versions, shared links and the download.
Desktop screenshots of all seven tabs for both example statuses in both
themes are in docs/images/m7b/.

## 2026-12-18 · M8 complete

Built the knowledge base with topic histories and document views, the
evaluation dashboard and the About page. Added route titles, description,
Open Graph artwork, a stamp favicon and a custom 404. Set NEXT_PUBLIC_SITE_URL
at build time for absolute sharing links outside localhost.

Moved timeline actions into named HTML buttons, labelled keyboard-scrollable
regions and retained the Ask heading after submission. Spaced the supersession
arrow away from labels, outlined timeline text, aligned archive filters,
improved document metadata contrast, centred metric headings and adjusted
dashboard typography and section spacing.

Playwright with the local API and mock LLM passed all nine tests. Axe reported
no serious or critical violations across the tested routes and answer panels
in light and dark at 1440 and 375 px. No page overflow or application console
errors appeared. Chromium logs the deliberate 404 response. Reviewed six PNGs
in docs/images/readme/ generated with CAPTURE_README=1 make e2e.
Lint, 296 backend tests and 21 frontend tests passed.
The Next.js production build passed with network access for fonts.

## 2026-12-18 · M9 release packaging

Published the [status classifier](https://huggingface.co/rrayyann7811/chronoverity-status-classifier)
with an inference-only file list, metrics, MIT license and generated card. Warmup
installs an absent classifier atomically. A fresh local Git clone fetched a
byte-identical weights file from the public Hub. Native setup, warmup, ingestion,
both development servers, health and every demo status passed in mock hybrid mode.

Added the [showcase](../README.md), report renderer, citation file, demo GIF,
[architecture](architecture.md) and [walkthrough](demo_script.md). Experiment
metrics come from frozen JSON. The complete historical evaluation also requires
the archived original checkpoint. It is separate from the public demo model.

The clean local CI sequence passed with the Hub offline for backend tests.
It covered locked installation, lint, pytest, generated README consistency,
frontend type checking, Vitest and a production build. The latest hosted
[successful run](https://github.com/rrayyann7811/chronoverity/actions/runs/50266136651)
predates these local release commits. History checks found no matching credential
patterns, committed environment files or oversized Git blobs. The example
environment covers backend settings and frontend public URLs.

Compose passed from the temporary clone with release packaging applied and
empty volumes. The Docker build verified the Linux CPU wheel against the
existing lockfile after a slow single download. Bootstrap installed the
classifier and created the index. The homepage, health, all answer statuses
with classifier predictions and every evaluation report endpoint passed.
The first question downloads additional models. The temporary stack was
removed after verification. No models, thresholds, corpus or reports changed.
