import pytest

from app.retrieval.fusion import rrf


def test_rrf() -> None:
    scores = rrf(["a", "b"], ["b", "c"])
    assert list(scores) == ["b", "a", "c"]
    assert scores == pytest.approx({"a": 1 / 61, "b": 1 / 62 + 1 / 61, "c": 1 / 62})
    assert rrf([], []) == {}
