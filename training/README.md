# Training and evaluation (AGENTS.md §10)

## Train the status classifier on Google Colab

1. From the repository root, run `make setup` once, then `make colab-bundle`.
   This builds the v2 splits on Apple MPS and creates `dist/colab_bundle.zip`.
   Keep it zipped. The first run needs the retrieval, QA, NLI and tokenizer
   caches or network access for their downloads. No LLM key is needed.
   Use `make synthetic-v2` to regenerate only the data. See the build notes below.
2. Sign in at [Google Colab](https://colab.research.google.com/). Choose **File → Upload notebook**
   and select `training/colab_train.ipynb` from the repository.
3. Choose **Runtime → Change runtime type → T4 GPU → Save**. Click Connect.
   If a GPU is unavailable, try again later. Training stays on Colab.
4. Run each cell with its play button in order. Wait for the check mark before
   moving on. Cell 1 checks the GPU. Cell 2 installs the Python 3.13 dependencies using
   Colab's CUDA-enabled PyTorch. NumPy 2.1+ has Python 3.13 wheels. Use
   protobuf 6.33.5+ for generated code compatibility. This dedicated runtime
   removes TensorFlow and tf-keras and sets USE_TF=0 for PyTorch training. If prompted, restart the session and resume at cell 3.
5. In cell 3, click **Choose Files** and upload `dist/colab_bundle.zip`.
   Cell 4 starts training. Keep the tab open. Up to four epochs run, with
   early stopping after two epochs without a validation macro-F1 improvement.
   For unstable mixed precision, append `--no-fp16` to the shell command and rerun cell 4 in a fresh session after steps 3–5.
6. Cell 5 displays validation and test metrics for the best checkpoint.
   Matrix rows are true labels and columns are predicted labels, ordered by
   numeric ID. Synthetic scores do not measure performance on Kestrelwood.
7. Run cell 6 and allow the browser download. Save `status-classifier.zip`
   before disconnecting. From the repository root on macOS run
   `mkdir -p models` then `unzip ~/Downloads/status-classifier.zip -d models`.
   Check that `models/status-classifier/` directly contains `config.json`,
   `model.safetensors`, tokenizer files, `label_map.json` and `metrics.json`.
   Keep this folder out of Git. Keep rules mode active until v2 passes validation.

Optional Hub publication requires a write token in the Colab runtime's
`HF_TOKEN` environment variable. Use Colab Secrets and avoid pasting a token
in the notebook. Add `--push-to-hub your-account/your-repo` to cell 4's
shell command only if you intend to upload the trained model.

## Fit ranking weights

Run `make fit-weights` after ingestion and calibration. The search uses
answerable retrieval validation queries only, holding the conflict decisions
fixed while recomputing final ranks. See `results/weights_fit.md` for the
comparison and `backend/app/scoring/weights.json` for the selected settings.

The reported v1 T4 run took about 3.6 minutes and stopped after epoch 3. Synthetic validation and test macro-F1 were both 1.0. Cell 4 streams the training logs.

## Local classifier validation

Run `make classifier-check` after installing a new export. It compares
synthetic test accuracy with Colab and records an MPS precision decision
beside the model. Missing or stale precision records default to fp32.
Run `make tune-hybrid` for the validation-only grid and sampled peak MPS
driver bytes. The default is rules. Switch to hybrid only for a validation macro-F1 gain of at least 0.02.

## Evaluate the frozen configuration

After ingestion, synthetic generation and classifier installation, run
`make eval`. It reads the 48 handwritten questions, runs the six status
configurations and scores the v2 validation probes built from the synthetic marine organisation.
The status comparison uses question-level bootstrap resampling. Each draw
uses the same six labels, including zero F1 for an absent class. The two
abstaining labels are INSUFFICIENT and UNSUPPORTED. Timing excludes
generation, verification, model loading and probe inference.

Use `make eval ARGS=--llm` only for a budgeted full-hybrid run. Replay the on-disk cache first, including strict retries. A complete cache needs no network. Otherwise check
the provider's remaining-request header on the model listing and, when
necessary, on a one-token completion. Skip remote generation unless the
remaining quota covers 1.5 times the misses, rounded up. A provider key, model name and enabled cache
are required. Raw questions and evidence are sent to the configured provider
on cache misses. Review the three files under `results/` before rerunning,
since a new evaluation replaces the report. The API exposes the most recent
JSON at `GET /api/eval/latest`. Missing reports return HTTP 404.

After a disconnect, the harness replays the cache and checks the outstanding budget before one reconnect. A subsequent invocation also resumes from disk.
For offline recovery use `make eval ARGS=--cache-only`. This mode never
constructs a provider HTTP client. The report lists incomplete question IDs
and excludes them from generation metrics. Status metrics always use all
48 questions. A partial run can overrepresent topics early in the test file.

## How the v2 data build works

Run `make synthetic-v2` to create four corpora and their questions with seed
42. The build uses a separate temporary Chroma/BM25 index and SQLite
metadata database per organisation, with the same calibrated models and
weights as the application. Reranking, QA and NLI use the production
candidate batches on MPS. No generation provider is invoked.

Progress is logged every 50 questions. Each completed pipeline result is
committed to `data/synthetic_v2/cache.sqlite` immediately. Repeat the command
after an interruption. It skips matching question, corpus, code and model
settings fingerprints and regenerates the text with the latest formatter.
Use `make synthetic` only to reproduce the v1 template set.

In `data/synthetic_v2/`, audit.jsonl records all designed questions and rule
predictions, including rejected rows. Keep a row only if every required
document is in the six selected sources or set-aside list. Off-topic
questions have no required documents. Agreement in stats.json measures
matches among retained rows. The separate agreement_all includes drops.
Rules are a diagnostic only. The trainer consumes text and the designed
label, ignoring the audit fields.

Hold out Vayun Marine Logistics for validation. Split the other three by
organisation, service and attribute as a single fact key, so time variants
of one fact stay together. The in-domain test set uses 10% of those keys,
rounded to the nearest whole group. The generated probes.jsonl includes
same-valued circulars, removed values and low-authority contradictions.
For changed documents the builder reindexes and rescores the interventions
instead of editing classifier strings. The authority control uses real
retrieval from the original validation corpus.

Only the Neelvan sample documents and aggregate stats are tracked.
The Colab ZIP contains three splits and the standalone trainer. After
training v2, run the parity check and validation grid on the new export.
The v1 classifier has not been trained on the extra evidence fields.
