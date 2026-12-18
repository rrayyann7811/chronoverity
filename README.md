# ChronoVerity AI

Ask about a policy on any date and see which notices support it, which expired and where issuers disagree.

[![CI](https://github.com/rrayyann7811/chronoverity/actions/workflows/ci.yml/badge.svg)](https://github.com/rrayyann7811/chronoverity/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.11-blue)](backend/pyproject.toml)
[![Next.js](https://img.shields.io/badge/Next.js-App_Router-black)](frontend/package.json)
[![Hugging Face](https://img.shields.io/badge/Hugging_Face-status_classifier-gold)](https://huggingface.co/rrayyann7811/chronoverity-status-classifier)

![Conflicting examination and finance circulars shown side by side](docs/images/readme/ask-contested-light.png)

## The problem

An expired fee notice can still be the closest match for a student's question.
Equally authoritative offices can publish different amounts for the same service.
ChronoVerity checks when each notice applies, whether it answers the question and whether the sources agree before drafting a cited response.

**Kestrelwood Institute of Technology and all documents in this demo are fictional.**

## Six answer statuses

| Status | Meaning | Try asking |
|---|---|---|
| CURRENT | Applicable evidence supports a direct answer | How much attendance do I need to keep? |
| PERIOD_SPECIFIC | The answer depends on a particular window | Do I have to pay the late registration fee right now? |
| OUTDATED | Only an expired notice answers the question | How much do I pay for a year in the hostel now? |
| CONTESTED | Applicable sources disagree and neither wins | How much does re-evaluation cost for one paper? |
| INSUFFICIENT | The archive covers the subject but omits a needed fact | What CGPA do I need for the merit scholarship? |
| UNSUPPORTED | No relevant document was found | What's KIT's placement rate? |

Use the example buttons to restore each question's reference date. Follow the [demo script](docs/demo_script.md) for a guided tour.

## Results

<!-- results:start -->

**Plain RAG 33.3% → ChronoVerity 79.2%** answer-status accuracy on 48 handwritten questions.

### Ablations · 95% bootstrap intervals

| Configuration | Accuracy | Macro-F1 | Abstention precision | Abstention recall |
|---|---|---|---:|---:|
| vanilla | 33.3% (20.8%–45.9%) | 22.2% (19.1%–24.8%) | 100.0% | 50.0% |
| +temporal | 62.5% (47.9%–75.0%) | 55.5% (49.1%–60.0%) | 100.0% | 50.0% |
| +authority+conflict | 66.7% (54.2%–79.2%) | 60.5% (48.8%–69.2%) | 66.7% | 50.0% |
| full-rules | 75.0% (62.5%–85.4%) | 74.3% (61.9%–84.4%) | 70.0% | 87.5% |
| classifier-v1-only | 45.8% (31.2%–60.4%) | 40.9% (28.5%–51.0%) | 53.3% | 100.0% |
| classifier-only | 66.7% (52.1%–79.2%) | 66.2% (49.2%–78.4%) | 61.9% | 81.2% |
| full-hybrid | 79.2% (66.7%–89.6%) | 79.4% (66.3%–89.3%) | 73.7% | 87.5% |

Status validation selected a confidence threshold of 0.95 on 36 questions. Intervals above use 1,000 resamples of the separate test set.

### Hybrid generation

| Verified answers | Questions with targets | Expected text present | Valid citations | Mean claim support | Fallback rate |
|---:|---:|---:|---:|---:|---:|
| 39 | 40 | 82.5% | 94.7% | 87.2% | 7.7% |

Expected text counts questions with all required substrings. Citation validity checks in-range markers after repair. Support and fallback rates use answers sent to verification.

### Synthetic classifier accuracy · 95% Wilson intervals

| Model | In-domain test | Validation | Validation split |
|---|---|---|---|
| v1 | 100.0% (99.4%–100.0%) | 100.0% (99.4%–100.0%) | Held-out fact groups |
| v2 | 99.5% (98.0%–99.9%) | 92.9% (91.3%–94.2%) | Held-out organisation |

The fictional corpus is small. With 48 questions, hybrid and full-rules intervals overlap. The synthetic splits differ and examples share fact groups, so the intervals can understate uncertainty. With recomputed signals, the classifier handled only 4 of 185 agreeing-duplicate probes correctly. Rules exclude identical answer spans from conflict detection. A confident classifier can still override the rule verdict.

Sources include the [evaluation](results/eval_latest.json), [validation sweep](results/hybrid_tuning.json), [original](results/classifier_training_metrics.json) and [revised](results/classifier_v2_training_metrics.json) training reports, and [paired probes](results/probe_comparison.json). Regenerate with `make readme-results`.

<!-- results:end -->

## How it works

```mermaid
flowchart TD
    Q[Question and as-of date] --> P[Parse scope]
    P -->|Content query| R[BM25 and dense search]
    R --> F[Rank fusion and cross-encoder]
    P -->|Date or range| T[Partition by validity]
    F --> T
    T --> E[Extract answer spans and score authority]
    E --> C[Detect and resolve conflicts]
    C --> S[Rank evidence]
    S --> H[Rules and status classifier]
    H -->|Unsupported| A[Return answer and trace]
    H -->|Other statuses| G[Generate cited answer]
    G --> V[Verify claims]
    V -->|Supported| A
    V -->|Low support| B[Retry then extract if needed]
    B --> A
```

**Separate time from content.** A date in the question takes precedence over the date picker, which defaults to today. Removing the temporal phrase keeps it from distorting lexical search, embedding similarity, reranking and extractive QA. Temporal filtering still uses the original scope.

**Rank the evidence.** Reciprocal rank fusion combines keyword and vector results. A cross-encoder reranks candidates. Logistic calibration (Platt scaling with an extra cosine feature for relevance) maps model scores to probabilities on retrieval validation data. QA checks the expected answer type, so prose without a number cannot supply a fee.

`S = αR + βT + γA + δE − λC`

Relevance **R**, temporal fit **T**, source authority **A** and answerability **E** raise a passage's score. Unresolved contradiction **C** lowers it. [Learned weights](backend/app/scoring/weights.json) control the trade-offs.

**Check conflicts.** Compare distinct answers from relevant documents whose dates overlap and whose answer sentences are sufficiently similar. Test contradiction in both directions. Resolve by supersession, then authority, then recency within an issuer. Keep both sides of an unresolved dispute.

**Choose a status.** Rules check for no relevant evidence, expired-only support for a present question, unresolved disagreement, missing detail and bounded applicability, in that order. Otherwise the answer is current. The [classifier](https://huggingface.co/rrayyann7811/chronoverity-status-classifier) learned from synthetic timelines passed through real retrieval and scoring. Status validation selected the hybrid confidence cutoff. Rules retain unsupported decisions and handle low-confidence predictions.

**Verify each fact.** Unsupported questions skip generation. For other answers, natural language inference checks factual claims against cited sentence windows and issuer and date metadata. Supported uncited facts can regain a citation. Low support triggers a stricter retry, then a flagged extractive fallback. [Architecture and decision log](docs/architecture.md)

## Gallery

[Watch the short demo GIF](docs/images/demo.gif) · [Follow the narrated walkthrough](docs/demo_script.md)

| Last known hostel fee | Policy history |
|---|---|
| ![Dark timeline with expired notices](docs/images/readme/ask-outdated-dark.png) | ![Attendance versions](docs/images/readme/knowledge.png) |

<details>
<summary>Evaluation, About and mobile screenshots</summary>

[![Evaluation dashboard](docs/images/readme/evaluation.png)](docs/images/readme/evaluation.png)
[![How the archive answers](docs/images/readme/about.png)](docs/images/readme/about.png)

<img src="docs/images/readme/ask-mobile-390.png" width="390" alt="Conflict comparison on a phone">
</details>

## Quickstart

Install [uv](https://docs.astral.sh/uv/), Python 3.11 and Node.js 20.9+ with npm. Use a network connection for packages, fonts and public models. Run from the repository root.

```sh
git clone https://github.com/rrayyann7811/chronoverity.git
cd chronoverity
sed 's/^LLM_PROVIDER=.*/LLM_PROVIDER=mock/' .env.example > .env
make setup
make warmup
make ingest
```

Warmup downloads the public classifier when absent. No Hub login, Colab session or API key is needed. Mock mode runs retrieval, classification and verification locally with deterministic answer generation.

In separate terminals at the project root run `make dev-backend` and `make dev-frontend`. Open [Ask](http://localhost:3000) and check [API health](http://localhost:8000/api/health) for a ready index.

For hosted answers, set a single `LLM_PROVIDER=openai_compatible` in the root `.env`, supply `OPENAI_COMPAT_MODEL` and a [Groq key](https://console.groq.com/keys) (free tier optional), then restart the backend. Keep credentials out of Git. Hosted generation sends questions and selected evidence to the provider.

### Docker Compose

With Docker Compose installed, clone and prepare the same mock `.env` above. Skip native setup and stop any local development servers. Run `docker compose up --build`. The backend downloads models and builds a missing index on startup. Wait for health before opening the same URLs. The first question can take several minutes while the remaining inference models download. Subsequent requests reuse them. Stop with `docker compose down`. Named volumes retain the model cache and index. The optional `llm` profile starts Ollama. Pull the chosen model before using that provider.

With either mock stack running, run `python3 -m training.release_check` from the root to check the homepage, health, classifier and each status. For a public build, set `NEXT_PUBLIC_SITE_URL` and `NEXT_PUBLIC_API_URL` before building. Compose reads them from the root `.env`. Native Next.js reads `frontend/.env.local`.

## Reproduce the experiments

Use a disposable checkout because these commands rewrite fitted artifacts and reports. Run the native quickstart first.

- Run `make calibrate` and `make fit-weights` on retrieval validation.
- Run `make synthetic-v2`, then follow the [Colab training guide](training/README.md) to bundle the splits and train on a GPU. Preserve the downloaded release separately before installing a new checkpoint.
- Run `make tune-hybrid` on status validation. Freeze settings before testing.
- The full historical comparison also needs the archived v1 checkpoint in `models/status-classifier-v1/`. It is separate from the published model. With both checkpoints installed, run `make eval` for status metrics. Use `make eval ARGS=--llm` with a configured provider and sufficient quota for generation metrics.
- Run `make readme-results` to refresh the tables from reports. The [frozen evaluation](results/eval_latest.md) is available without retraining.

## Project map

```text
backend/app/    API, indexing, retrieval, scoring and verification
frontend/       Ask, knowledge base, evaluation and About
training/       Synthetic data, Colab, evaluation and publishing
data/           Fictional notices and evaluation splits
results/        Archived experiments and error analysis
docs/           Architecture, demo and screenshots
```

| Layer | Tools |
|---|---|
| API and records | FastAPI, Pydantic, SQLModel, SQLite |
| Search | BM25, BGE, Chroma, MiniLM |
| Evidence and classification | RoBERTa QA, DeBERTa NLI and status classifier, scikit-learn |
| Generation | OpenAI-compatible endpoints, Ollama or mock |
| Interface and testing | Next.js, TypeScript, Tailwind, pytest, Vitest, Playwright, axe |

## Limitations and future work

The archive depends on curated dates and issuer metadata. A missing successor can make a stale answer look like the last available rule. NLI can miss paraphrases, and entailment cannot establish that a source itself is true. Future work should test real archives across institutions, add agreeing duplicates to training and measure performance on overlapping amendments.

## Related work

- Zhang et al., [MRAG: A Modular Retrieval Framework for Time-Sensitive Question Answering](https://arxiv.org/abs/2412.15540) — query and time decomposition, TempRAGEval.
- Joren et al., [Sufficient Context: A New Lens on Retrieval Augmented Generation Systems](https://arxiv.org/abs/2411.06037), ICLR 2025 — evidence sufficiency.
- Cattan et al., [DRAGged into Conflicts](https://arxiv.org/abs/2506.08500), 2025 — CONFLICTS benchmark and conflict-type taxonomy.
- Hou et al., [WikiContradict](https://arxiv.org/abs/2406.13805), NeurIPS 2024 Datasets and Benchmarks — conflicting Wikipedia evidence.
- Asai et al., [Self-RAG](https://arxiv.org/abs/2310.11511) and Yan et al., [Corrective Retrieval Augmented Generation](https://arxiv.org/abs/2401.15884) — critique and retrieval correction.
- He et al., [DeBERTaV3](https://arxiv.org/abs/2111.09543) — the classifier backbone.

## License

[MIT](LICENSE) · [Cite this software](CITATION.cff)
