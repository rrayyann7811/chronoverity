"""Release invariants that run without network or model files."""

import json
from unittest.mock import Mock

import pytest
from dotenv import dotenv_values
from training.render_readme_results import END, START, render

from app import bootstrap
from app.config import ROOT, Settings


def test_example_environment_covers_settings() -> None:
    values = dotenv_values(ROOT / ".env.example")
    assert set(values) == set(Settings.model_fields) | {
        "NEXT_PUBLIC_API_URL",
        "NEXT_PUBLIC_SITE_URL",
    }
    assert not values["OPENAI_COMPAT_API_KEY"]


@pytest.mark.parametrize("ready", [False, True])
def test_compose_first_start(monkeypatch: pytest.MonkeyPatch, ready: bool) -> None:
    settings = Settings(_env_file=None)
    classifier, rebuild, embedder = Mock(), Mock(), Mock()
    monkeypatch.setattr(bootstrap, "get_settings", lambda: settings)
    monkeypatch.setattr(bootstrap, "ensure_classifier", classifier)
    monkeypatch.setattr(bootstrap, "index_ready", lambda _: ready)
    monkeypatch.setattr(bootstrap, "get_embedder", embedder)
    monkeypatch.setattr(bootstrap, "rebuild", rebuild)
    bootstrap.prepare()
    classifier.assert_called_once_with(settings)
    if ready:
        embedder.assert_not_called()
        rebuild.assert_not_called()
    else:
        rebuild.assert_called_once_with(settings, embedder.return_value)


def test_release_docs_match_reports_and_demo() -> None:
    readme = (ROOT / "README.md").read_text()
    assert readme.split(START)[1].split(END)[0].strip() == render()
    script = (ROOT / "docs/demo_script.md").read_text()
    examples = json.loads((ROOT / "data/eval/examples.json").read_text())
    covered = {
        row["status"]
        for row in examples
        if f"| {row['status']} | {row['question']} | {row['as_of']} |" in script
    }
    assert covered == {row["status"] for row in examples}
