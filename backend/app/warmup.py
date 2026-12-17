"""Prime the two model caches used through M2."""

import logging

from app.config import get_settings
from app.ingestion.indexer import get_embedder
from app.retrieval.reranker import get_reranker

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    get_embedder().encode(["Campus policies"])
    if get_settings().RERANKER_ENABLED:
        get_reranker().logits([("What is the policy?", "Campus policies")])
    logging.getLogger(__name__).info("Retrieval models ready")
