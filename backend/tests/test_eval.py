import json
from pathlib import Path
from unittest.mock import Mock

import httpx
import pytest
from fastapi.testclient import TestClient
from training.eval_generation import preflight, summarize
from training.eval_metrics import LABELS, metrics
from training.probes import perturb

from app.api import routes
from app.config import get_settings
from app.main import app


def test_metrics() -> None:
    perfect = metrics(LABELS, LABELS)
    assert perfect["accuracy"] == perfect["macro_f1"] == 1
    assert perfect["accuracy_ci"] == [1, 1]
    truth = ["CURRENT", "INSUFFICIENT", "UNSUPPORTED", "CURRENT"]
    pred = ["UNSUPPORTED", "UNSUPPORTED", "CURRENT", "CURRENT"]
    m = metrics(truth, pred)
    assert m == metrics(truth, pred, seed=42)
    assert m["errors"] == 3 and m["accuracy"] == 0.25
    assert m["confusion_matrix"][4][5] == 1
    assert m["abstention_recall"] == m["abstention_precision"] == 0.5
    assert m["macro_f1"] == pytest.approx(0.5 / 6)
    assert m["accuracy_ci"] == [0, 0.75]
    assert m["macro_f1_ci"][0] <= m["macro_f1"] <= m["macro_f1_ci"][1]


@pytest.mark.parametrize(
    "first,second",
    [("₹1,500", "Rs. 900"), ("1000 rupees", "₹2,000"), ("3 days", "15 days")],
)
def test_counterfactuals(first: str, second: str) -> None:
    a = f"[1] state=valid valid=2023..open | The fee at Birch is {first}."
    b = f"[2] state=valid valid=2024..open | Birch sets the fee at {second}."
    noise = "[3] state=expired | Birch sets the fee at 30."
    row = {
        "label": "CONTESTED",
        "group": "Birch/fee",
        "text": "Fee?\n" + a + "\n" + b + "\n" + noise,
    }
    assert perturb(row) == row["text"].replace(second, first)
    row.update(label="CURRENT", text="Fee?\n" + a + "\n" + noise)
    edited = perturb(row)
    assert (
        first not in edited
        and "Birch reviews the fee" in edited
        and edited.endswith(noise)
    )


def test_low_budget(monkeypatch: pytest.MonkeyPatch) -> None:
    cfg = get_settings()
    monkeypatch.setattr(cfg, "LLM_PROVIDER", "openai_compatible")
    monkeypatch.setattr(cfg, "OPENAI_COMPAT_API_KEY", "fake")
    monkeypatch.setattr(cfg, "LLM_CACHE", True)
    client = Mock()
    client.get.return_value = httpx.Response(
        200, headers={"x-ratelimit-remaining-requests": "69"}
    )
    context = Mock()
    context.__enter__ = Mock(return_value=client)
    context.__exit__ = Mock(return_value=False)
    monkeypatch.setattr(httpx, "Client", Mock(return_value=context))
    model, note = preflight(47)
    assert model is None and "69" in note
    client.post.assert_not_called()


def test_generation_denominators() -> None:
    result = summarize(
        [
            {
                "contains": True,
                "facts": 2,
                "cited": 1,
                "support": 0.5,
                "fallback": True,
            },
            {
                "contains": None,
                "facts": 0,
                "cited": 0,
                "support": None,
                "fallback": False,
            },
        ]
    )
    assert result["answer_contains_accuracy"] == result["fallback_rate"] == 1
    assert result["citation_validity"] == result["mean_support_rate"] == 0.5


def test_latest(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "latest.json"
    monkeypatch.setattr(routes, "EVAL_PATH", path)
    client = TestClient(app)
    assert client.get("/api/eval/latest").status_code == 404
    doc = {"configurations": {"full-rules": {"accuracy": 0.5}}}
    path.write_text(json.dumps(doc))
    assert client.get("/api/eval/latest").json() == doc


@pytest.mark.parametrize(
    "remaining,allowed", [("5", True), ("4", False), ("unknown", False)]
)
def test_quota_probe(
    monkeypatch: pytest.MonkeyPatch, remaining: str, allowed: bool
) -> None:
    cfg = get_settings()
    monkeypatch.setattr(cfg, "LLM_PROVIDER", "openai_compatible")
    monkeypatch.setattr(cfg, "OPENAI_COMPAT_API_KEY", "fake")
    monkeypatch.setattr(cfg, "LLM_CACHE", True)
    transport = httpx.MockTransport(
        lambda req: httpx.Response(
            200,
            headers={"x-ratelimit-remaining-requests": remaining}
            if req.method == "POST"
            else {},
        )
    )
    client = httpx.Client(transport=transport)
    monkeypatch.setattr(httpx, "Client", lambda **kw: client)
    monkeypatch.setattr("training.eval_generation.OpenAICompatibleLLM", Mock())
    model, note = preflight(3)
    assert (model is not None) == allowed and remaining in note


def test_offline_replay(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from training.eval_generation import CacheMiss, CacheOnly

    from app.generation.llm import RemoteLLM

    cfg = get_settings()
    monkeypatch.setattr(cfg, "LLM_CACHE", True)
    monkeypatch.setattr(cfg, "LLM_CACHE_PATH", str(tmp_path / "test.db"))
    monkeypatch.setattr(cfg, "OPENAI_COMPAT_MODEL", "fake")
    replay = CacheOnly()
    with pytest.raises(CacheMiss):
        replay.complete([], 0.0, 10)
    source = RemoteLLM(cfg, "fake")
    monkeypatch.setattr(source, "request", Mock(return_value="Cached."))
    source.complete([], 0.0, 10)
    assert replay.complete([], 0.0, 10) == "Cached."
    with pytest.raises(CacheMiss):
        replay.complete([], 0.0, 11)


def test_resume_counts_only_misses(monkeypatch: pytest.MonkeyPatch) -> None:
    from openai import APIConnectionError
    from training import eval_generation as gen

    cache = {"hit"}
    live = Mock()
    pre = Mock(return_value=(live, "budget checked"))
    monkeypatch.setattr(gen, "preflight", pre)
    attempted = []

    def generate(name: str, llm: object) -> dict[str, str]:
        if name in cache:
            return {"answer": name}
        if isinstance(llm, gen.CacheOnly):
            raise gen.CacheMiss
        attempted.append(name)
        if attempted == ["a", "b"]:
            raise APIConnectionError(
                request=httpx.Request("POST", "https://example.invalid")
            )
        cache.add(name)
        return {"answer": name}

    monkeypatch.setattr(gen, "generate", generate)
    rows = [{"id": n, "request": (n,)} for n in ("hit", "a", "b")]
    note = gen.fill_generation(rows, True)
    assert "Disconnected" in note
    assert [c.args[0] for c in pre.call_args_list] == [2, 1]
    assert attempted == ["a", "b", "b"] and all("generation" in r for r in rows)


def test_complete_cache_skips_preflight_http(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(httpx, "Client", Mock(side_effect=AssertionError))
    assert preflight(0)[0] is None


def test_version_comparison(monkeypatch: pytest.MonkeyPatch) -> None:
    from training import evaluate

    from app.schemas import AnswerStatus as S
    from app.status import features
    from tests.test_status import source

    monkeypatch.setattr(features, "token_count", lambda text: len(text.split()))
    monkeypatch.setattr(
        evaluate,
        "get_retriever",
        Mock(
            return_value=Mock(
                retrieve=lambda q, s, t: t.update(partition=0, temporal_score=0) or []
            )
        ),
    )
    monkeypatch.setattr(evaluate, "score", Mock(return_value=([source()], [], [], {})))
    monkeypatch.setattr(
        evaluate, "get_qa", Mock(return_value=Mock(answer=Mock(return_value=[])))
    )
    v1, v2 = Mock(), Mock()
    v1.predict.return_value = (S.CONTESTED, {"CONTESTED": 0.99})
    v2.predict.return_value = (S.CURRENT, {"CURRENT": 1.0})
    result = evaluate.evaluate_row(
        {
            "id": "toy",
            "question": "Fee?",
            "as_of": "2026-12-15",
            "expected_status": "CURRENT",
        },
        v2,
        v1,
    )
    assert "rel=" not in v1.predict.call_args.args[0]
    assert "rel=" in v2.predict.call_args.args[0]
    assert result["statuses"]["classifier-v1-only"] == S.CONTESTED
    assert (
        result["statuses"]["classifier-only"]
        == result["statuses"]["full-hybrid"]
        == S.CURRENT
    )
    assert (
        set(evaluate.MODES)
        == set(result["times"])
        == set(result["docs"])
        == set(result["statuses"])
    )


def test_paired_signal_scoring() -> None:
    from training.probes import measure

    model = Mock()
    model.batch.side_effect = lambda texts: [(label, {}) for label in texts]
    rows = [
        {
            "kind": "identical_values",
            "original": "CONTESTED",
            "frozen": "CONTESTED",
            "fresh": "CURRENT",
            "expected": "CURRENT",
        }
    ]
    assert measure(model, rows, "frozen")["identical_values"]["correct_changes"] == 0
    assert measure(model, rows, "fresh")["identical_values"]["correct_changes"] == 1


@pytest.mark.parametrize("name", sorted(routes.REPORTS))
def test_published_reports(name: str) -> None:
    response = TestClient(app).get("/api/eval/" + name)
    assert response.status_code == 200
    assert response.json() == json.loads(
        routes.EVAL_PATH.with_name(name + ".json").read_text()
    )


@pytest.mark.parametrize(
    "name", ["demo_real_contested", "eval_latest.json", "unknown", "..%2F.env"]
)
def test_report_allowlist(name: str) -> None:
    assert TestClient(app).get("/api/eval/" + name).status_code == 404
