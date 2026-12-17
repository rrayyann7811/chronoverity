FROM python:3.11-slim
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
WORKDIR /srv/backend
COPY backend/pyproject.toml backend/uv.lock ./
# The Linux torch source in pyproject.toml uses CPU wheels.
RUN uv sync --locked --no-dev
COPY backend/app ./app
WORKDIR /srv
COPY data/corpus data/corpus
COPY data/eval/examples.json data/eval/examples.json
EXPOSE 8000
CMD ["backend/.venv/bin/uvicorn", "app.main:app", "--app-dir", "backend", "--host", "0.0.0.0", "--port", "8000"]
