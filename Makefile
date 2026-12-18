.PHONY: setup dev-backend dev-frontend test lint ingest eval

setup:
	uv sync --project backend
	npm ci --prefix frontend

dev-backend:
	uv run --project backend uvicorn app.main:app --app-dir backend --reload --reload-dir backend/app

dev-frontend:
	npm run dev --prefix frontend

test:
	cd backend && LLM_PROVIDER=mock uv run pytest

lint:
	uv run --project backend ruff check backend training
	npm run lint --prefix frontend

ingest:
	PYTHONPATH=backend uv run --project backend python -m app.ingestion.indexer

eval:
	PYTHONPATH=backend:. uv run --project backend python -m training.evaluate $(ARGS)

.PHONY: warmup retrieval-check
warmup:
	PYTHONPATH=backend uv run --project backend python -m app.warmup

retrieval-check:
	PYTHONPATH=backend uv run --project backend python training/retrieval_check.py

.PHONY: calibrate
calibrate:
	PYTHONPATH=backend uv run --project backend python training/calibrate.py

.PHONY: status-check
status-check:
	LLM_PROVIDER=mock PYTHONPATH=backend uv run --project backend python training/status_check.py

.PHONY: demo-check
demo-check:
	STATUS_MODE=rules PYTHONPATH=backend uv run --project backend python training/demo_check.py

.PHONY: synthetic colab-bundle fit-weights
synthetic:
	PYTHONPATH=backend uv run --project backend python training/generate_synthetic.py

.PHONY: synthetic-v2
synthetic-v2:
	LLM_PROVIDER=mock PYTHONPATH=backend:. uv run --project backend python -m training.build_classifier_data

colab-bundle: synthetic-v2
	mkdir -p dist
	uv run --project backend python -m zipfile -c dist/colab_bundle.zip data/synthetic_v2/train.jsonl data/synthetic_v2/val.jsonl data/synthetic_v2/test.jsonl training/train_status_classifier.py

fit-weights:
	PYTHONPATH=backend uv run --project backend python training/fit_weights.py

.PHONY: tune-hybrid classifier-check
classifier-check:
	PYTHONPATH=backend:. uv run --project backend python -m training.classifier_check

tune-hybrid:
	PYTHONPATH=backend:. uv run --project backend python -m training.tune_hybrid

.PHONY: e2e
e2e:
	npm run e2e --prefix frontend

.PHONY: publish-model
publish-model:
	PYTHONPATH=backend:. uv run --project backend python -m training.publish_model

.PHONY: readme-results
readme-results:
	python3 -m training.render_readme_results
