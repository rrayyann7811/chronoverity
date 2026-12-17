"""Prime the four local models used through M3."""

import logging

from app.conflict.nli import get_nli
from app.features.answerability import get_qa
from app.ingestion.indexer import get_embedder
from app.retrieval.reranker import get_reranker

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    get_embedder().encode(["Campus policies"])
    get_reranker().logits([("What is the policy?", "Campus policies")])
    get_qa().answer("What is allowed?", ["Jeans are allowed."])
    get_nli().predict([("Jeans are allowed.", "Jeans are banned.")])
    logging.getLogger(__name__).info("All four local models ready")
