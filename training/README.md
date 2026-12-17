# Training and evaluation (AGENTS.md §10)

## Train the status classifier on Google Colab

1. From the repository root, run `make setup` once, then `make colab-bundle`.
   This generates the seeded splits and creates `dist/colab_bundle.zip`.
   Keep it zipped. The first run may fetch the xsmall SentencePiece vocabulary.
   No API key is needed. Use `make synthetic` to regenerate just the data.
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
   Keep this folder out of Git. Pipeline integration belongs to M6.

Optional Hub publication requires a write token in the Colab runtime's
`HF_TOKEN` environment variable. Use Colab Secrets and avoid pasting a token
in the notebook. Add `--push-to-hub your-account/your-repo` to cell 4's
shell command only if you intend to upload the trained model.

## Fit ranking weights

Run `make fit-weights` after ingestion and calibration. The search uses
answerable retrieval validation queries only, holding the conflict decisions
fixed while recomputing final ranks. See `results/weights_fit.md` for the
comparison and `backend/app/scoring/weights.json` for the selected settings.

The reported T4 run took about 3.6 minutes and stopped after epoch 3. Synthetic validation and test macro-F1 were both 1.0. Cell 4 streams the training logs.

## Local classifier validation

Run `make classifier-check` after installing a new export. It compares
synthetic test accuracy with Colab and records an MPS precision decision
beside the model. Missing or stale precision records default to fp32.
Run `make tune-hybrid` for the validation-only grid and sampled peak MPS
driver bytes. The M6 defaults are hybrid with confidence at least 0.95.

## Evaluate the frozen configuration

After ingestion, synthetic generation and classifier installation, run
`make eval`. It reads the 48 handwritten questions, runs the six status
configurations and edits synthetic test examples in memory for the probes.
The status comparison uses question-level bootstrap resampling. Each draw
uses the same six labels, including zero F1 for an absent class. The two
abstaining labels are INSUFFICIENT and UNSUPPORTED. Timing excludes
generation, verification, model loading and probe inference.

Use `make eval ARGS=--llm` only for a budgeted full-hybrid run. This checks
the provider's remaining-request header on the model listing and, when
necessary, on a one-token completion. It skips generation below 70 or
with no confirmed allowance. A provider key, model name and enabled cache
are required. Raw questions and evidence are sent to the configured provider
on cache misses. Review the three files under `results/` before rerunning,
since a new evaluation replaces the report. The API exposes the most recent
JSON at `GET /api/eval/latest`. Missing reports return HTTP 404.

If a provider connection fails, remaining questions use the cache only.
For offline recovery use `make eval ARGS=--cache-only`. This mode never
constructs a provider HTTP client. The report lists incomplete question IDs
and excludes them from generation metrics. Status metrics always use all
48 questions. A partial run can overrepresent topics early in the test file.
