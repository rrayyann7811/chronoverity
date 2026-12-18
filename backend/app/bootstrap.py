"""Prepare a persistent Compose installation before serving requests."""

from app.config import get_settings
from app.ingestion.indexer import get_embedder, index_ready, rebuild
from app.warmup import ensure_classifier


def prepare() -> None:
    settings = get_settings()
    ensure_classifier(settings)
    if not index_ready(settings):
        rebuild(settings, get_embedder())


if __name__ == "__main__":
    prepare()
