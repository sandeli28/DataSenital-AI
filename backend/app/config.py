from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = "development"
    database_url: str = "sqlite:///./datasentinel.db"
    redis_url: str = "redis://localhost:6379/0"
    api_base_url: str = "http://localhost:8000/api/v1"
    groq_api_key: str = ""
    groq_model: str = "llama-3.1-8b-instant"
    jwt_secret: str = "change-this-development-secret"
    credential_encryption_key: str = "change-this-local-key"
    max_payload_bytes: int = 5_242_880
    max_log_sample_rows: int = 100
    max_investigation_rounds: int = 3
    max_evidence_tool_calls: int = 20
    investigation_deadline_seconds: int = 120
    db_statement_timeout_ms: int = 10_000


@lru_cache
def get_settings() -> Settings:
    return Settings()
