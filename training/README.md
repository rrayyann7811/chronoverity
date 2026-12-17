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
   moving on. Cell 1 checks the GPU. Cell 2 installs pinned dependencies using
   Colab's CUDA-enabled PyTorch. If prompted, restart the session and resume at cell 3.
5. In cell 3, click **Choose Files** and upload `dist/colab_bundle.zip`.
   Cell 4 starts training. Keep the tab open. Up to four epochs run, with
   early stopping after two epochs without a validation macro-F1 improvement.
   For unstable mixed precision, add `"--no-fp16"` after the script name in
   the command list and rerun cell 4 in a fresh session after steps 3–5.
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
in the notebook. Add `"--push-to-hub", "your-account/your-repo"` to cell 4's
command list only if you intend to upload the trained model.

## Fit ranking weights

Run `make fit-weights` after ingestion and calibration. The search uses
answerable retrieval validation queries only, holding the conflict decisions
fixed while recomputing final ranks. See `results/weights_fit.md` for the
comparison and `backend/app/scoring/weights.json` for the selected settings.
