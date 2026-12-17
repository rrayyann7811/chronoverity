from datetime import date
from pathlib import Path

import pytest

from app.ingestion.loader import load_corpus, load_document

NOTICE = """---
doc_id: test
title: Test
topic: test
version: 1
issuer: Test Office
source_type: official_policy
published_date: 2026-01-01
valid_from: null
valid_to: null
---
Text.
"""


def test_loader(tmp_path: Path) -> None:
    for name in ["README.md", "_draft.md", "readme.md"]:
        (tmp_path / name).write_text("ignored")
    (tmp_path / "test.md").write_text(NOTICE)
    ((meta, body),) = load_corpus(tmp_path)
    assert meta.published_date == date(2026, 1, 1)
    assert meta.valid_from is None and body == "Text."


@pytest.mark.parametrize(
    ("old", "new", "field"),
    [
        ("title: Test", "", "title"),
        ("2026-01-01", "2026-02-30", "published_date"),
        ("official_policy", "gossip", "source_type"),
        ("version: 1", "version: true", "version"),
        ("valid_to: null", "valid_to: null\nrogue: true", "rogue"),
    ],
)
def test_bad_notice(tmp_path: Path, old: str, new: str, field: str) -> None:
    path = tmp_path / "bad.md"
    path.write_text(NOTICE.replace(old, new))
    with pytest.raises(ValueError, match=rf"(?s)bad.md.*{field}"):
        load_document(path)
