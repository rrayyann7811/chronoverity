FROM python:3.11-slim
RUN pip install --no-cache-dir uv==0.13.7
WORKDIR /srv/backend
COPY backend/pyproject.toml backend/uv.lock backend/docker_wheel.py ./
# The Linux torch source in pyproject.toml uses CPU wheels.
RUN --mount=type=cache,target=/root/.cache/uv --mount=type=tmpfs,target=/tmp/wheels \
    set -e; export UV_HTTP_TIMEOUT=300 UV_LINK_MODE=copy; \
    if python docker_wheel.py; then \
      uv sync --locked --no-dev --no-install-package torch; \
      uv pip install --no-deps --no-index --find-links /tmp/wheels torch; \
    else uv sync --locked --no-dev; fi; \
    uv pip check
COPY backend/app ./app
WORKDIR /srv
COPY data/corpus data/corpus
COPY data/eval/examples.json data/eval/examples.json
COPY results/*.json results/
ENV PATH="/srv/backend/.venv/bin:$PATH" PYTHONPATH=/srv/backend
EXPOSE 8000
CMD ["sh", "-ec", "python -m app.bootstrap && exec uvicorn app.main:app --host 0.0.0.0 --port 8000"]
