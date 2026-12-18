"""Prepare all local models for inference."""

import logging
from collections.abc import Callable
from pathlib import Path
from tempfile import TemporaryDirectory

from huggingface_hub import snapshot_download

from app.config import ROOT, Settings, get_settings
from app.conflict.nli import get_nli
from app.features.answerability import get_qa
from app.ingestion.indexer import get_embedder
from app.retrieval.reranker import get_reranker

MODEL_FILES = (
    "config.json",
    "model.safetensors",
    "label_map.json",
    "spm.model",
    "tokenizer_config.json",
    "special_tokens_map.json",
    "added_tokens.json",
    "metrics.json",
)


def ensure_classifier(
    settings: Settings, download: Callable[..., str] = snapshot_download
) -> None:
    """Install a complete snapshot atomically, preserving local training outputs."""
    target = ROOT / settings.STATUS_CLASSIFIER_PATH
    if target.exists():
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as tmp:
        stage = Path(tmp) / "classifier"
        download(
            repo_id=settings.HF_MODEL_REPO,
            local_dir=stage,
            allow_patterns=list(MODEL_FILES),
            token=False,
        )
        for name in MODEL_FILES:
            if not (stage / name).is_file():
                raise FileNotFoundError(name)
        stage.rename(target)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    ensure_classifier(get_settings())
    get_embedder().encode(["Campus policies"])
    get_reranker().logits([("What is the policy?", "Campus policies")])
    get_qa().answer("What is allowed?", ["Jeans are allowed."])
    get_nli().predict([("Jeans are allowed.", "Jeans are banned.")])
    logging.getLogger(__name__).info("Local models ready")
