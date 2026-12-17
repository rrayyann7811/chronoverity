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
        "index_ready": index_ready(get_settings()),
    }
