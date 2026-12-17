import numpy as np
import pytest

from app.conflict import detector


@pytest.fixture
def similar_sentences(monkeypatch: pytest.MonkeyPatch) -> None:
    class Same:
        def encode(self, texts: list[str]) -> np.ndarray:
            return np.ones((len(texts), 2))

    monkeypatch.setattr(detector, "get_embedder", Same)
