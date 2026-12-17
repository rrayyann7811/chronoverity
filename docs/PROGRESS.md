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
