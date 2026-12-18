# AGENTS.md — ChronoVerity AI

> **This file is the single source of truth for this repository.**
> Every coding agent (Codex or otherwise) must read it fully before making changes,
> implement only the milestone it is asked to implement, and keep the code consistent with it.

---

## 1. What we are building

**ChronoVerity AI** is a temporal, conflict-aware and self-verifying Retrieval-Augmented Generation (RAG) system.

Conventional RAG retrieves "relevant" text and answers. ChronoVerity also decides **what kind of answer it is**:
whether the evidence is current, outdated, valid only for a period, contradicted by an equally authoritative
source, insufficient, or absent. Every answer is returned with one of six **answer statuses**, cited evidence,
a per-document score breakdown, detected conflicts, and claim-level verification.

The demo knowledge base is the policy documents of a **fictional** college, *Kestrelwood Institute of Technology*.
All names, figures and documents in the demo corpus are invented.

---

## 2. The six answer statuses

| Status | Meaning | What the answer must do |
|---|---|---|
| `CURRENT` | Supported by evidence valid at the reference date, with no unresolved conflict | Answer directly with citations |
| `OUTDATED` | The only answer-bearing evidence has expired (validity ended before the reference date) and no valid replacement exists | Give the last known answer, state the date it stopped being valid, and warn it may no longer apply |
| `PERIOD_SPECIFIC` | The answer holds only for a bounded period: the user asked about a specific past/future date or range, or the evidence is a temporary rule with an end date | Answer and state the exact validity window |
| `CONTESTED` | Two or more evidence passages valid at the reference date contradict each other and the conflict cannot be resolved by supersession, authority or same-issuer recency | Present each position with its source; do not pick a side |
| `INSUFFICIENT` | Relevant evidence exists but does not contain enough to answer definitively | Say what is known, what is missing; never guess |
| `UNSUPPORTED` | Nothing relevant in the knowledge base | Say the knowledge base does not cover this. **No LLM call.** |

Enum name in code: `AnswerStatus`. String values exactly as in the first column.

---

## 3. Pipeline (in order)

1. **Temporal scope parsing** — detect explicit dates/years/ranges in the question (`dateparser` + regex for
   years, academic years like `2023-24`, "as of", "in", "before", "after"). An explicit date in the question
   overrides the `as_of` request field; `as_of` overrides today. Output: `TemporalScope`. Remove its matched text and dangling temporal prepositions to form `content_query` for BM25, dense retrieval, reranking and extractive QA. Temporal logic uses the original scope.
   Preserve line breaks in chunks and UI snippets. The reranker and QA use `model_text(chunk)`,
   keeping headings on separate lines and excluding Markdown markers, list numbering and notice headers, dates, references and signatures.
   NLI uses the answer sentences extracted from that same clean text.
2. **First-stage retrieval** — BM25 top `TOP_K_FIRST_STAGE` + dense (Chroma) top `TOP_K_FIRST_STAGE`,
   fused with Reciprocal Rank Fusion (k = 60).
3. **Re-ranking** — cross-encoder on the top `TOP_K_RERANK` fused candidates. Fit R with logistic
   regression on the reranker logit and dense query–chunk cosine (§8.1).
   If `RERANKER_ENABLED=false`, `R` = min-max-normalised RRF score.
4. **Temporal partition** — each candidate gets `validity_state` ∈ {`valid`, `expired`, `future`, `unknown`}
   relative to the scope (§8.2). `expired` and `future` candidates go to the `set_aside` list with that reason.
   A valid successor sets its predecessor aside as `superseded` only if it covers the entire scope (§8.2).
5. **Feature computation** — compute T, A and E for every candidate, including expired evidence. Only kept candidates participate in conflict detection (§8).
   Resolved-conflict losers are set aside with reason `overridden_by_authority` or `overridden_by_recency`.
6. **Final scoring** — `S = α·R + β·T + γ·A + δ·E − λ·C`; keep top `top_k` as `evidence` (1-based citation ids).
7. **Status decision** — rules, classifier or hybrid (§8.6, §10).
8. **Generation** — status-specific prompt (§8.7); the LLM must cite `[n]`. `UNSUPPORTED` skips the LLM.
9. **Verification** — split the answer into claims; NLI entailment of each claim against its cited evidence.
   If `support_rate < 0.5`, regenerate once with a stricter prompt; if it still fails, return an extractive
   fallback (the answer sentences from the top evidence) and set `verification.passed=false`.
10. **Response assembly** — `AskResponse` with trace and timings.

---

## 4. Repository layout

```
chronoverity/
├── AGENTS.md
├── README.md
├── LICENSE                         # MIT
├── Makefile
├── docker-compose.yml
├── .env.example
├── .github/workflows/ci.yml
├── docs/
│   ├── PROGRESS.md                 # updated after every milestone
│   ├── architecture.md
│   └── images/
├── backend/
│   ├── pyproject.toml              # uv-managed, Python 3.11
│   ├── Dockerfile
│   ├── app/
│   │   ├── main.py                 # FastAPI app, CORS, routers
│   │   ├── config.py               # pydantic-settings Settings
│   │   ├── schemas.py              # API contract (§7)
│   │   ├── pipeline.py             # orchestrates §3
│   │   ├── api/routes.py
│   │   ├── db/                     # SQLModel tables + session
│   │   ├── ingestion/              # loader.py, chunker.py, indexer.py
│   │   ├── retrieval/              # bm25.py, dense.py, fusion.py, reranker.py
│   │   ├── temporal/               # scope.py, validity.py
│   │   ├── features/               # authority.py, answerability.py, temporal_score.py
│   │   ├── conflict/               # nli.py, detector.py, resolver.py
│   │   ├── scoring/                # scorer.py, weights.json
│   │   ├── status/                 # rules.py, classifier.py, features.py, decide.py
│   │   ├── generation/             # llm.py (providers), prompts.py, citations.py
│   │   └── verification/           # claims.py, verifier.py
│   └── tests/                      # unit tests; slow tests marked @pytest.mark.slow
├── training/
│   ├── generate_synthetic.py
│   ├── train_status_classifier.py  # Colab-friendly
│   ├── fit_weights.py
│   ├── evaluate.py
│   └── README.md
├── data/
│   ├── corpus/                     # demo documents (.md with YAML front matter)
│   ├── eval/
│   │   ├── handwritten.jsonl       # TEST set — never used for tuning
│   │   ├── retrieval_val.jsonl     # VALIDATION set for weight fitting
│   │   └── examples.json           # curated demo questions shown in the UI
│   ├── synthetic/                  # generated (gitignored except a small sample)
│   └── index/                      # Chroma + BM25 (gitignored)
├── models/                         # trained classifier (gitignored; published to HF Hub)
├── results/                        # eval outputs (eval_latest.json / .md)
└── frontend/                       # Next.js App Router + TypeScript + Tailwind + shadcn/ui
    ├── app/                        # / (Ask), /knowledge, /evaluation
    ├── components/
    └── lib/                        # api.ts, types.ts (mirrors schemas.py)
```

---

## 5. Tech stack and models

| Concern | Choice |
|---|---|
| Backend | Python 3.11, FastAPI, Pydantic v2, pydantic-settings, SQLModel (SQLite), uv, ruff, pytest |
| Keyword retrieval | `rank-bm25` |
| Dense retrieval | `sentence-transformers` with `BAAI/bge-small-en-v1.5`, stored in Chroma (persistent, local) |
| Re-ranker | `cross-encoder/ms-marco-MiniLM-L-6-v2` (cross-encoder) |
| NLI (conflicts + verification) | `cross-encoder/nli-deberta-v3-xsmall` — **read label order from `model.config.id2label`, never hard-code** |
| Answerability (E) | `deepset/tinyroberta-squad2` |
| Status classifier | fine-tuned `microsoft/deberta-v3-xsmall` (6 classes) |
| LLM | provider abstraction: `ollama`, `openai_compatible` (default) (Groq / OpenRouter / LM Studio / etc.), `mock` (tests) |
| Dates | `dateparser`, `python-dateutil` |
| Frontend | Next.js (latest stable, App Router), TypeScript, Tailwind, shadcn/ui, lucide-react |
| Packaging | Docker Compose (backend, frontend, optional `ollama` service under a compose profile) |
| CI | GitHub Actions: ruff + pytest (backend, slow tests excluded), lint + build (frontend) |

All models load lazily, once (cached), on `DEVICE=auto` (CUDA, then Apple MPS, then CPU).
Every model wrapper implements a small `Protocol` so tests can inject fakes.

### 5.1 Target hardware: MacBook Air M3, 8 GB unified memory
- All local models together must stay under ~1.5 GB of memory.
- The LLM runs remotely by default (OpenAI-compatible API, Groq free tier; Gemini's OpenAI-compatible endpoint as backup). A local 7–8B model does not fit in 8 GB alongside everything else. Ollama with a 3B model is an optional offline fallback.
- Develop natively (uv + npm). Docker Compose is only for the final fresh-clone check.
- Classifier training happens on Google Colab, never locally.

### 5.2 LLM provider requirements (generation/llm.py)
- One interface, complete(messages, temperature, max_tokens) -> str, implemented by OpenAICompatibleLLM (openai SDK with a custom base_url), OllamaLLM and MockLLM.
- Retry HTTP 429 and 5xx up to four times with exponential backoff and jitter. Honour Retry-After and use LLM_TIMEOUT_S.
- LLM_MAX_TOKENS defaults to 1024 including reasoning. Send LLM_REASONING_EFFORT (low by default, blank disables) to compatible chat endpoints, dropping it for the session after HTTP 400. Empty and length-limited answers fail and are never cached.
- Limit requests over a rolling minute with LLM_MAX_RPM (8) and LLM_MAX_TPM (7000), estimating one token per four characters and reconciling returned usage. LLM_EVIDENCE_MAX (4) limits prompt sources while preserving IDs and all unresolved contested positions.
- On-disk response cache (SQLite at LLM_CACHE_PATH) keyed by SHA-256 of (model, messages, temperature, max_tokens, reasoning effort), enabled by LLM_CACHE=true.
- The API key is read only from the environment (.env), never logged, never committed.

---

## 6. Data

### 6.1 Document format

Each file in `data/corpus/` is Markdown with YAML front matter:

```yaml
---
doc_id: attendance-policy-v2          # unique, kebab-case
title: Minimum Attendance Policy (Revised)
topic: attendance                     # groups versions of the same subject
version: 2
issuer: Academic Council              # who issued it (used for same-issuer recency)
source_type: official_policy          # see authority table §8.3
authority: null                       # optional override in [0,1]
published_date: 2023-06-15
valid_from: 2023-07-01                # null = unknown
valid_to: null                        # null = open-ended / still in force
supersedes: attendance-policy-v1      # optional doc_id
---
Body text...
```

Chunking: split by headings/paragraphs, target ~120–220 words, overlap one sentence. Chunks inherit the
document metadata. `chunk_id = f"{doc_id}#{n}"`.

### 6.2 Demo corpus scenario matrix (fictional Kestrelwood Institute of Technology)

The corpus must contain **at least** these documents so that every status is demonstrable:

| Topic | Documents | Designed to demonstrate |
|---|---|---|
| attendance | v1: 75% minimum, valid 2019-07-01 → 2023-06-30; v2: 80%, valid 2023-07-01 → open, supersedes v1 | `CURRENT` today; `PERIOD_SPECIFIC` for "in 2021" |
| grading | v1: relative grading, 2018-07-01 → 2024-06-30; v2: absolute grading, 2024-07-01 → open, supersedes v1 | `CURRENT`; `PERIOD_SPECIFIC` |
| hostel-fee | 2022-23: ₹60,000; 2023-24: ₹65,000; 2024-25: ₹70,000 (each valid Jul 1 → Jun 30); **no later document** | `OUTDATED` today; `PERIOD_SPECIFIC` for "2023-24" |
| library-hours | official handbook (official_policy, 2024-01-01 → open): 08:00–22:00; student blog (blog, published 2024-03-10): "open 24×7" | `CURRENT` with a conflict **resolved by authority** |
| reevaluation-fee | Examination Cell circular (official_circular, 2025-01-10, open): ₹500 per paper; Finance Office circular (official_circular, 2025-01-12, open): ₹750 per paper | `CONTESTED` (different issuers, same tier) |
| late-registration-waiver | waiver of late registration fee, valid 2026-11-01 → 2027-03-31 | `PERIOD_SPECIFIC` (temporary rule) |
| merit-scholarship | policy says a merit scholarship exists and the CGPA cut-off is "notified annually by the Scholarship Committee"; **no cut-off document exists** | `INSUFFICIENT` for "What CGPA is needed?" |
| online-exams | online exams permitted 2020-04-01 → 2021-12-31; no later document | `OUTDATED` for "Can students take exams online?" |
| dress-code | fictional local news (news, 2023): "jeans banned"; official notice (official_policy, 2023 → open): no formal dress code except labs | `CURRENT`, resolved by authority |
| distractors | 8–12 neutral documents (canteen, Wi-Fi, bus routes, sports, clubs, anti-ragging, ID cards) | noise |
| — | nothing about placements, faculty salaries, or anything off-topic | `UNSUPPORTED` |

### 6.3 Evaluation files

`data/eval/handwritten.jsonl` — **test set**, ≥ 48 questions, ≥ 8 per status, explicit `as_of` for determinism
(use `2026-12-15` for "today" questions):

```json
{"id": "q001", "question": "What is the minimum attendance requirement?", "as_of": "2026-12-15",
 "expected_status": "CURRENT", "expected_answer_contains": ["80%"], "notes": "v2 supersedes v1"}
```

`data/eval/retrieval_val.jsonl` — **validation set** for weight fitting, ≥ 32 queries, worded differently from the
test set: `{"id", "question", "as_of", "gold_doc_ids": [...]}`.

`data/eval/examples.json` — 2 curated demo questions per status with explicit as_of dates, served by `GET /api/examples`.

---

## 7. API contract (`backend/app/schemas.py` ⇄ `frontend/lib/types.ts`)

These must stay in sync. Change both or neither.

```python
class AnswerStatus(str, Enum):
    CURRENT = "CURRENT"; OUTDATED = "OUTDATED"; PERIOD_SPECIFIC = "PERIOD_SPECIFIC"
    CONTESTED = "CONTESTED"; INSUFFICIENT = "INSUFFICIENT"; UNSUPPORTED = "UNSUPPORTED"

class AskRequest(BaseModel):
    question: str            # 1..500 chars
    as_of: date | None = None
    top_k: int = 6           # 1..10
    debug: bool = True

class TemporalScope(BaseModel):
    kind: Literal["implicit_now", "explicit_point", "explicit_range"]
    reference_date: date
    start: date | None = None
    end: date | None = None
    matched_text: str | None = None

class ScoreBreakdown(BaseModel):
    R: float; T: float; A: float; E: float; C: float; S: float

class Evidence(BaseModel):
    id: int                  # 1-based citation number (0 for set-aside items)
    doc_id: str; chunk_id: str; title: str; issuer: str; source_type: str
    authority: float
    published_date: date
    valid_from: date | None; valid_to: date | None
    validity_state: Literal["valid", "expired", "future", "unknown"]
    set_aside_reason: Literal["expired", "future", "superseded",
                              "overridden_by_authority", "overridden_by_recency"] | None = None
    snippet: str
    answer_span: str | None = None
    scores: ScoreBreakdown

class Conflict(BaseModel):
    chunk_a: str; chunk_b: str
    sentence_a: str; sentence_b: str
    contradiction_prob: float
    resolved: bool
    resolution: Literal["supersedes", "authority", "same_issuer_recency"] | None = None
    winner: str | None = None   # chunk_id

class Claim(BaseModel):
    kind: Literal["factual", "meta"]
    text: str; supported: bool; entailment: float; evidence_id: int | None; citation_repaired: bool = False

class Verification(BaseModel):
    claims: list[Claim]; support_rate: float; passed: bool; regenerated: bool

class StatusDecision(BaseModel):
    status: AnswerStatus
    confidence: float
    source: Literal["rules", "classifier", "hybrid"]
    rule_status: AnswerStatus
    classifier_status: AnswerStatus | None = None
    classifier_probs: dict[str, float] | None = None
    reasons: list[str]

class Trace(BaseModel):
    timings_ms: dict[str, float]
    candidates_first_stage: int
    set_aside_count: int
    llm_model: str

class AskResponse(BaseModel):
    question: str
    answer: str
    status: AnswerStatus
    status_decision: StatusDecision
    temporal_scope: TemporalScope
    evidence: list[Evidence]
    set_aside: list[Evidence]
    conflicts: list[Conflict]
    verification: Verification | None
    trace: Trace | None = None  # omitted when debug=false

class DocumentSummary(BaseModel):
    doc_id: str; title: str; topic: str; version: int | None; issuer: str; source_type: str
    authority: float; published_date: date; valid_from: date | None; valid_to: date | None
    supersedes: str | None; superseded_by: str | None

class DocumentDetail(DocumentSummary):
    content: str
```

Endpoints (prefix `/api`):

| Method | Path | Returns |
|---|---|---|
| GET | `/meta` | `{version, status_mode, classifier_loaded, llm_provider, llm_model, weights: {alpha, beta, gamma, delta, lambda}, thresholds: {TAU_REL, TAU_ANS, THETA_CONTRA, SIM_MIN, CLASSIFIER_MIN_CONFIDENCE}, models: {embedding, reranker, nli, qa, classifier}}` |
| GET | `/health` | `{status, version, llm_provider, status_mode, index_ready: bool, api_key_configured: bool}` |
| POST | `/debug/retrieve` | Debug only. Accepts `{question, as_of?}` and returns `{scope, content_query, kept, set_aside}` with ranks, RRF, R, validity, reason and T. |
| POST | `/debug/score` | Debug only. Accepts `{question, as_of?, top_k?}` and returns `{scope, content_query, evidence, set_aside, conflicts, answerability_reasons, timings_ms}`. |
| POST | `/ask` | `AskResponse` with trace omitted when `debug=false`. |
| GET | `/documents` | `list[DocumentSummary]` (filter `?topic=`) |
| GET | `/documents/{doc_id}` | `DocumentDetail` |
| GET | `/topics/{topic}/timeline` | versions of a topic ordered by `valid_from` |
| POST | `/ingest` | rebuilds indexes; `{documents, chunks}` |
| GET | `/examples` | contents of `data/eval/examples.json` |
| GET | `/eval/{name}` | JSON reports allowlisted by stem: `eval_latest`, `hybrid_tuning`, `classifier_training_metrics` (v1), `classifier_v2_training_metrics`, `retrieval_check`, `calibration`, `probe_comparison`. Unknown or missing reports return 404. |
| GET | `/eval/latest` | contents of `results/eval_latest.json` (404 if absent) |

---

## 8. Algorithms and math

All feature values are in **[0, 1]**.

### 8.1 Ranking function

```
S(q, d) = α·R + β·T + γ·A + δ·E − λ·C
```

Weights live in `backend/app/scoring/weights.json` (`alpha, beta, gamma, delta, lambda`).
Defaults before fitting: `0.40, 0.20, 0.15, 0.25, 0.30`.

`make calibrate` compares plain and class-balanced logistic regressions for R and E on the top reranked
candidates in `retrieval_val.jsonl` only. Never fit on handwritten questions. For R, positive
pairs are answerable queries paired with gold documents. All remaining pairs are negative.
R is the fitted probability using the raw reranker logit and cosine of the normalized prefixed
query and stored chunk vectors. Store both fits in `backend/app/scoring/calibration.json`
with model IDs, feature order, coefficients, intercepts, fit date and sample counts. Missing
or mismatched fits log a warning and fall back to sigmoid of the raw logit or QA margin.
Choose TAU_REL and TAU_ANS at score splits maximizing candidate-level balanced accuracy
using the fit labels and applying the answer-type guard for E. Report in-sample unweighted
Brier loss before and after fitting, before the type guard. For each score select the plain fit if its Brier loss beats raw sigmoid and balanced accuracy falls by at most one percentage point relative to the balanced fit. Otherwise retain the balanced fit.

### 8.2 Temporal validity and T

Validity interval `[valid_from, valid_to]` (open ends allowed).
- `implicit_now` / `explicit_point`: valid if the interval contains `reference_date`.
- `explicit_range`: valid if the interval **overlaps** `[start, end]`.
- For a range, set aside an overlapping predecessor as `superseded` only if the successor covers the **whole range**. A 2023 attendance query keeps both policies.
- `valid_from` null → `unknown`.
- Ended before the scope → `expired`; starts after the scope → `future`.

`T`:
- `valid` → 1.0
- `unknown` → `exp(−|reference_date − published_date|.days / TAU_DAYS)`
- `expired` / `future` (only for set-aside display) → `exp(−gap_days / TAU_DAYS)`, where `gap_days` is the distance from the scope to the interval

### 8.3 Authority A

| source_type | A |
|---|---|
| regulator | 1.00 |
| official_policy | 0.90 |
| official_circular | 0.85 |
| department_notice | 0.70 |
| news | 0.50 |
| blog | 0.30 |
| forum | 0.20 |

A front-matter `authority` value overrides the table.

### 8.4 Evidence/answerability E (per chunk)

Run SQuAD2 QA on the content query and cleaned chunk. The margin is the best span score
minus the sum of the CLS start and end logits. E is the fitted probability from that margin.
Fit positives are gold chunks for answerable queries. Negatives are their non-gold chunks
and gold chunks for insufficient queries. Retain the best span and its containing sentence.
QA spans cannot cross line breaks. Newlines separate headings and list items from subsequent sentences.

Classify the question as DATE (when, till when, which date/year), NUMERIC (how much/many,
what fee, percentage, CGPA, cut-off, amount or cost, minimum or maximum), or ANY. DATE
requires a date or year and NUMERIC requires a digit. Otherwise set E to zero and record
`answer type mismatch` for that chunk in the debug response. ANY has no span-type constraint.
Note: set-level sufficiency is decided in §8.6, not here.

### 8.5 Conflict detection, resolution and C

Among the top `M = 10` non-set-aside candidates by preliminary score `αR + βT + γA + δE`:
1. Require different documents, different normalized answer spans, and both `R ≥ TAU_REL`
   and `E ≥ TAU_ANS` for each candidate. Their inclusive validity intervals must overlap
   (missing bounds are open). Consecutive attendance versions in 2023 are a succession
   and cannot override one another. Require BGE answer-sentence cosine ≥ SIM_MIN.
   Calibrate SIM_MIN at the midpoint between the weakest designed pair and the strongest
   non-designed pair passing all other guards. Use the retrieval validation queries plus
   the two-topic controls in `similarity_val.jsonl` for this check only. If the groups overlap,
   maximize balanced accuracy instead. Keep THETA_CONTRA at 0.70.
2. `p = max(NLI(sent_i → sent_j).contradiction, NLI(sent_j → sent_i).contradiction)` on the answer sentences.
3. If `p ≥ THETA_CONTRA` → conflict. Resolve in this order:
   1. one `supersedes` the other → newer wins (`supersedes`)
   2. `|A_i − A_j| ≥ AUTHORITY_MARGIN` → higher authority wins (`authority`)
   3. same `issuer` → later `published_date` wins (`same_issuer_recency`)
   4. otherwise **unresolved**
4. Resolved losers → `set_aside` (`overridden_by_authority` / `overridden_by_recency`; `superseded` for rule 1).
5. `C_i = max p` over **unresolved** conflicts involving chunk *i*; 0 if none.

### 8.6 Rule-based status (evaluated in order; first match wins)

Let *selected* = final top-k evidence; *relevant* = `R ≥ TAU_REL`; *answer-bearing* = `E ≥ TAU_ANS`.

1. No candidate (including set-aside) is relevant → `UNSUPPORTED`
2. Scope is `implicit_now`, no non-set-aside candidate is relevant ∧ answer-bearing, but an `expired` one is → `OUTDATED`
3. An unresolved conflict exists among *selected* → `CONTESTED`
4. `max E` over *selected* `< TAU_ANS` → `INSUFFICIENT`
5. Scope is explicit (point/range not containing today), **or** the top evidence has a finite `valid_to` → `PERIOD_SPECIFIC`
6. Otherwise → `CURRENT`

Each rule appends a human-readable string to `StatusDecision.reasons`.
For OUTDATED, use up to two relevant, answer-bearing expired sources as citations,
latest valid_to first. Remove them from set_aside, retain expired validity, clear the
set-aside reason and number them from one. If the classifier is absent, classifier
and hybrid modes return the rule decision with reason `classifier not available`.

### 8.7 Generation prompts (`generation/prompts.py`)

One system prompt + one status-specific instruction block per status (see §2 "What the answer must do").
Evidence is passed as numbered blocks: `[n] (title | issuer | valid: from → to | source_type) text`.
Rules for the LLM: use only the evidence, cite every factual sentence with `[n]`, ≤ 120 words, no speculation.
Include the reference date and scope. Describe each relevant validity window separately.
Strip reasoning preambles and `<think>…</think>` content. Accept [1], [1, 2] and [1][2],
drop out-of-range IDs and flag uncited factual sentences. UNSUPPORTED bypasses generation.

### 8.8 Verification

Split the answer with `app/text.py`, associate citations with each sentence and remove the markers.
List meta statements about the answer or knowledge base but exclude them from support calculations.
For each factual claim, take maximum NLI entailment over every contiguous one-to-three-sentence
window of each cited chunk's model_text and a sentence giving issuer, publication and validity dates.
Use all evidence if uncited. Record the best evidence ID. Attach it to an uncited supported fact and set citation_repaired. A claim is supported at entailment ≥ 0.5.
Support rate is the fraction of supported factual claims, zero when no factual claims exist.
Below 0.5 retry once with stricter instructions. On another failure verify the extractive fallback
for display but retain passed=false and regenerated=true. UNSUPPORTED skips both generation and verification.

---

## 9. Configuration (`.env` → `app/config.py`)

```
APP_ENV=dev
CORPUS_DIR=./data/corpus
INDEX_DIR=./data/index
SQLITE_PATH=./data/chronoverity.db
LLM_PROVIDER=openai_compatible                  # ollama | openai_compatible | mock
LLM_CACHE=true
LLM_CACHE_PATH=./data/llm_cache.db
LLM_TIMEOUT_S=60
LLM_MAX_TOKENS=1024
LLM_REASONING_EFFORT=low
LLM_MAX_RPM=8
LLM_MAX_TPM=7000
LLM_EVIDENCE_MAX=4
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:7b-instruct
OPENAI_COMPAT_BASE_URL=https://api.groq.com/openai/v1
OPENAI_COMPAT_API_KEY=
OPENAI_COMPAT_MODEL=
EMBEDDING_MODEL=BAAI/bge-small-en-v1.5
EMBEDDING_QUERY_PREFIX="Represent this sentence for searching relevant passages: "
RERANKER_MODEL=cross-encoder/ms-marco-MiniLM-L-6-v2
RERANKER_ENABLED=true
NLI_MODEL=cross-encoder/nli-deberta-v3-xsmall
QA_MODEL=deepset/tinyroberta-squad2
STATUS_MODE=hybrid                    # rules | classifier | hybrid
STATUS_CLASSIFIER_PATH=./models/status-classifier
CLASSIFIER_MIN_CONFIDENCE=0.95
WEIGHTS_PATH=./backend/app/scoring/weights.json
TOP_K_FIRST_STAGE=50
TOP_K_RERANK=20
TAU_DAYS=365
TAU_REL=0.02704676401
TAU_ANS=0.06253419024
SIM_MIN=0.7425095737
THETA_CONTRA=0.70
AUTHORITY_MARGIN=0.20
DEVICE=auto
CORS_ORIGINS=http://localhost:3000
```

---

## 10. Training and evaluation

### 10.1 Synthetic data (`training/synth_corpora.py` and `training/build_classifier_data.py`)
- **Programmatic**, not LLM-labelled: build fact timelines (entity, attribute, value, validity, issuer,
  source_type) for **invented domains different from the demo corpus** (fictional companies, city
  services, sports leagues, clubs), then assemble (question, scope, evidence set) examples whose status
  label follows §8.6 by construction. Vary templates and paraphrases. Optional LLM paraphrasing behind a flag.
- Use `make synthetic-v2` to ingest each fictional organisation into its own temporary index. Run real retrieval through scoring with no LLM. Require every designed gold document in kept or set-aside evidence. Audit rule agreement independently of the designed label.
- Reserve the fourth organisation for validation and 10% of the remaining fact groups for an in-domain test. Keep full JSONL splits and cache in ignored `data/synthetic_v2/`. Track stats and one sample organisation. Use `make colab-bundle` for v2 training. The legacy `make synthetic` target reproduces v1.

### 10.2 Status classifier (`training/train_status_classifier.py`)
- Base `microsoft/deberta-v3-xsmall`, 6 labels, max length 512, up to 4 epochs with 10% warmup and early stopping on validation macro-F1, lr 3e-5, batch 16, fp16 if CUDA, seed 42.
- Input text is built **only** by `backend/app/status/features.py::build_classifier_input()`
  (shared by training and inference — no train/serve skew). Format:
  Before status selection, include question, scope kind, range and reference date, then up to four kept and two temporal set-aside items with state, source, authority, validity dates and answer context. Append coarse rel and ans buckets (cuts 0.03, 0.10, 0.40 and 0.80) and conflict resolution plus contradiction decile when present. Never expose raw scores or rule decisions. V1 changed 0/100 predictions when contested values became identical. Real retrieval signals and matched hard negatives let v2 learn beyond document count and sentence templates.
- Saves to `models/status-classifier/` with `label_map.json` and `metrics.json` (accuracy, macro-F1,
  per-class F1, confusion matrix). Optional `--push-to-hub <repo>`.
- Must run unchanged on Google Colab (free T4).

### 10.3 Hybrid status decision (`status/decide.py`)
- Use rules as the baseline. Default to hybrid (v2 at 0.95) only if its macro-F1 on status validation exceeds full-rules by at least 0.02. Ties favor rules for simplicity and latency.
- `rules`: §8.6 only.
- `classifier`: classifier argmax.
- `hybrid`: `UNSUPPORTED` from rules is final; otherwise use the classifier if its confidence
  ≥ `CLASSIFIER_MIN_CONFIDENCE`, else the rule status. Always fill both `rule_status` and `classifier_status`.

### 10.4 Weight fitting (`training/fit_weights.py`)
Grid search on `retrieval_val.jsonl`: α+β+γ+δ = 1 on a 0.1 grid, λ ∈ {0, 0.1, …, 0.5}.
Objective: MRR of the first gold document among valid evidence. Within 0.005 of best answerable-query MRR, minimize L1 distance to defaults. Write `weights.json` and a log of the top 10 settings.

### 10.5 Evaluation (`training/evaluate.py`)
Select the hybrid threshold on `status_val.jsonl` alone, using macro-F1 on
0.50 through 0.95 in 0.05 steps. Prefer the higher threshold on a tie.
Apply the minimum gain requirement in §10.3.

Run `make eval` on `handwritten.jsonl` (test only) with frozen settings.
1. `vanilla` ranks by R alone and returns CURRENT unless all candidates fall below TAU_REL.
2. `+temporal` adds partitioning, T, OUTDATED and PERIOD_SPECIFIC.
3. `+authority+conflict` adds A, conflict resolution and CONTESTED.
4. `full-rules` includes calibrated E, the answer-type guard and INSUFFICIENT.
5. `classifier-only` uses classifier argmax on the pre-decision state.
6. `full-hybrid` uses the selected threshold and preserves UNSUPPORTED.

Report status accuracy and macro-F1 with 95% bootstrap intervals (1,000
resamples, seed 42), per-class F1, confusion matrices, abstention precision
and recall, mean latency and synthetic shortcut probes. Generation is off
unless `make eval ARGS=--llm` is requested. Use the cache and only evaluate
full-hybrid generation after checking at least ceil(1.5 × uncached requests) remain. Replay cached attempts before checking the budget and resume from cache after a disconnect.
Write `results/eval_latest.json`, `results/eval_latest.md` and
`results/error_analysis.md`. Never tune on these results.

---

## 11. Frontend

Pages:
- **`/` Ask** — question box, **as-of date picker** ("time travel"), example-question chips (from `/api/examples`, one row per status).
  The answer view shows:
  - `StatusBadge` (CURRENT green, OUTDATED amber, PERIOD_SPECIFIC blue, CONTESTED purple, INSUFFICIENT orange, UNSUPPORTED slate) with confidence and reasons on hover
  - `AnswerCard` — answer text with `[n]` rendered as hoverable citation chips
  - `EvidenceTimeline` — horizontal validity bars per document, with a vertical line at the reference date; set-aside items greyed with their reason
  - `ScoreBreakdown` — table/bars of R, T, A, E, C, S per evidence item
  - `ConflictPanel` — sentence pairs, contradiction probability, resolution and winner
  - `VerificationPanel` — claims with ✓/✗ and entailment
  - `TracePanel` (collapsible) — stage timings, counts, model names
- **`/knowledge`** — documents grouped by topic, version timeline per topic, document viewer.
- **`/evaluation`** — renders `/api/eval/latest`: configuration comparison table, confusion matrix, per-class F1.

Clean, modern, responsive, dark-mode aware. Loading skeletons and error states. No mock data once the backend exists.

---

## 12. Working rules for agents

1. Read this file first. Implement **only** the milestone you are asked for. Do not refactor unrelated code.
2. Keep `schemas.py` and `frontend/lib/types.ts` identical in meaning.
3. Unit tests must **not** download models or call an LLM: use `LLM_PROVIDER=mock` and inject fake model
   wrappers. Tests that need real models are marked `@pytest.mark.slow` and excluded by default.
4. Type hints everywhere; small functions; docstrings on every scoring/math function citing the § of this file.
5. Use `logging`, not `print`. Set seeds wherever randomness is involved.
6. Never commit secrets, `.env`, model weights, `data/index/`, or full synthetic data.
7. If something is ambiguous, choose the simplest option consistent with this file and note it in the report.
8. If you cannot install packages or run commands in your sandbox, still write the files and list the exact
   commands the human must run.
9. After each milestone: run `make lint` and `make test`, append a dated entry to `docs/PROGRESS.md`, and commit
   with a Conventional Commit message (e.g. `feat(retrieval): hybrid BM25+dense with RRF (M2)`).
10. **End every milestone with a report** containing: (a) files created/changed, (b) commands run and their
    results, (c) test summary, (d) deviations from AGENTS.md and why, (e) manual steps for the human, (f) known issues.

---

## 13. Milestones

| ID | Scope | Done when |
|---|---|---|
| **M0** | Scaffold: layout, tooling, config, schemas, `/health`, mock `/ask`, Next.js skeleton, Makefile, Docker, CI, MIT license | `make test` passes; `/api/health` OK; frontend shows mock answer |
| **M1** | Demo corpus (§6.2) + eval files (§6.3) + ingestion: front matter, chunking, SQLite metadata, Chroma + BM25 indexes, `/ingest`, `/documents`, `/topics/{topic}/timeline`, `/examples` | `make ingest` builds indexes; document endpoints work; tests pass |
| **M2** | Retrieval (BM25, dense, RRF, reranker) + temporal scope parsing + validity partition + `T` | Unit tests for scope parsing (≥ 15 cases) and validity; retrieval smoke test |
| **M3** | `A`, `E`, conflict detection/resolution, `C`, scorer with `weights.json` | Library-hours and dress-code conflicts resolve by authority; re-evaluation fee stays unresolved |
| **M4** | LLM providers, prompts, citations, verification, rule-based status, full `/ask` pipeline with trace | All six statuses reproducible with the `examples.json` questions in `rules` mode |
| **M5** | Synthetic generator, classifier training script, weight fitting | Classifier trains on Colab; `metrics.json` produced; `weights.json` fitted |
| **M6** | Classifier inference + hybrid decision + evaluation harness + baselines | `results/eval_latest.md` generated with all 5 configurations |
| **M7** | Frontend Ask page with all components in §11 | All panels render real backend data |
| **M8** | `/knowledge` and `/evaluation` pages, polish, dark mode, responsive | Lighthouse-clean, no console errors |
| **M9** | Docker Compose full stack, README (demo GIF, architecture diagram, results, quickstart, model card link, limitations), `docs/architecture.md`, CI green | Fresh clone → `docker compose up` works |
