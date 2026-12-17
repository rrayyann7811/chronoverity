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
