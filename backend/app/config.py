from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import PositiveInt
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")

    APP_ENV: str = "dev"
    CORPUS_DIR: str = "./data/corpus"
    INDEX_DIR: str = "./data/index"
    SQLITE_PATH: str = "./data/chronoverity.db"
    LLM_PROVIDER: Literal["ollama", "openai_compatible", "mock"] = "openai_compatible"
    LLM_CACHE: bool = True
    LLM_CACHE_PATH: str = "./data/llm_cache.db"
    LLM_TIMEOUT_S: float = 60.0
    LLM_MAX_TOKENS: PositiveInt = 1024
    LLM_REASONING_EFFORT: str | None = "low"
    LLM_MAX_RPM: PositiveInt = 8
    LLM_MAX_TPM: PositiveInt = 7000
    LLM_EVIDENCE_MAX: PositiveInt = 4
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "qwen2.5:7b-instruct"
    OPENAI_COMPAT_BASE_URL: str = "https://api.groq.com/openai/v1"
    OPENAI_COMPAT_API_KEY: str = ""
    OPENAI_COMPAT_MODEL: str = ""
    EMBEDDING_MODEL: str = "BAAI/bge-small-en-v1.5"
    EMBEDDING_QUERY_PREFIX: str = (
        "Represent this sentence for searching relevant passages: "
    )
    RERANKER_MODEL: str = "cross-encoder/ms-marco-MiniLM-L-6-v2"
    RERANKER_ENABLED: bool = True
    NLI_MODEL: str = "cross-encoder/nli-deberta-v3-xsmall"
    QA_MODEL: str = "deepset/tinyroberta-squad2"
    STATUS_MODE: Literal["rules", "classifier", "hybrid"] = "hybrid"
    HF_MODEL_REPO: str = "rrayyann7811/chronoverity-status-classifier"
    STATUS_CLASSIFIER_PATH: str = "./models/status-classifier"
    CLASSIFIER_MIN_CONFIDENCE: float = 0.95
    WEIGHTS_PATH: str = "./backend/app/scoring/weights.json"
    TOP_K_FIRST_STAGE: int = 50
    TOP_K_RERANK: int = 20
    TAU_DAYS: int = 365
    TAU_REL: float = 0.02704676401
    TAU_ANS: float = 0.06253419024
    SIM_MIN: float = 0.7425095737
    THETA_CONTRA: float = 0.70
    AUTHORITY_MARGIN: float = 0.20
    DEVICE: str = "auto"
    CORS_ORIGINS: str = "http://localhost:3000"

    @property
    def corpus_path(self) -> Path:
        return ROOT / self.CORPUS_DIR

    @property
    def index_path(self) -> Path:
        return ROOT / self.INDEX_DIR

    @property
    def database_path(self) -> Path:
        return ROOT / self.SQLITE_PATH


@lru_cache
def get_settings() -> Settings:
    return Settings()
