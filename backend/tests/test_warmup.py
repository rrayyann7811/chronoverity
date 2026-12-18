from pathlib import Path

import pytest

from app.config import Settings
from app.warmup import MODEL_FILES, ensure_classifier


def test_download_once(tmp_path: Path) -> None:
    target = tmp_path / "model"
    settings = Settings(STATUS_CLASSIFIER_PATH=str(target), HF_MODEL_REPO="test/model")

    def download(
        *, repo_id: str, local_dir: Path, allow_patterns: list[str], token: bool
    ) -> str:
        assert repo_id == "test/model" and not token
        assert not target.exists()
        local_dir.mkdir()
        for name in allow_patterns:
            (local_dir / name).touch()
        return str(local_dir)

    ensure_classifier(settings, download)
    ensure_classifier(settings, download)
    assert {p.name for p in target.iterdir()} == set(MODEL_FILES)


def test_incomplete_snapshot(tmp_path: Path) -> None:
    target = tmp_path / "model"
    with pytest.raises(FileNotFoundError):
        ensure_classifier(Settings(STATUS_CLASSIFIER_PATH=str(target)), lambda **kw: "")
    assert not target.exists()
