from fastapi.testclient import TestClient

from app.config import get_settings
from app.ingestion.indexer import index_ready
from app.main import app


def test_health() -> None:
    response = TestClient(app).get("/api/health")
    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "version": app.version,
        "llm_provider": get_settings().LLM_PROVIDER,
        "status_mode": get_settings().STATUS_MODE,
        "api_key_configured": bool(get_settings().OPENAI_COMPAT_API_KEY.strip()),
        "index_ready": index_ready(get_settings()),
    }


def test_health_does_not_expose_key() -> None:
    from unittest.mock import patch

    with patch.object(get_settings(), "OPENAI_COMPAT_API_KEY", "test-only-sentinel"):
        response = TestClient(app).get("/api/health")
        assert response.json()["api_key_configured"] is True
        assert "test-only-sentinel" not in response.text


def test_meta() -> None:
    from unittest.mock import patch

    from app.scoring.scorer import load_weights

    cfg = get_settings()
    with (
        patch.object(cfg, "OPENAI_COMPAT_API_KEY", "private-sentinel"),
        patch("app.api.routes.cached") as model,
    ):
        for loaded in (False, True):
            model.cache_info.return_value.currsize = int(loaded)
            response = TestClient(app).get("/api/meta")
            assert response.status_code == 200
            assert "private-sentinel" not in response.text
            data = response.json()
            assert data["version"] == app.version
            assert data["status_mode"] == cfg.STATUS_MODE
            assert data["classifier_loaded"] is loaded
            assert data["llm_model"] == data["llm_provider"] == "mock"
            assert data["weights"] == load_weights()
            assert data["models"]["qa"] == cfg.QA_MODEL
            assert (
                data["thresholds"]["CLASSIFIER_MIN_CONFIDENCE"]
                == cfg.CLASSIFIER_MIN_CONFIDENCE
            )
        model.assert_not_called()
