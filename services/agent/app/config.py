from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """All config comes from environment variables (see .env.example)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://jobagent:change-me@postgres:5432/jobagent"
    webhook_shared_secret: str = "change-me"
    fit_threshold: int = 60
    run_token_budget: int = 50_000

    llm_provider: str = ""
    llm_api_key: str = ""
    llm_model_fast: str = ""
    llm_model_strong: str = ""
    embedding_model: str = ""
    reranker_model: str = ""
    search_api_key: str = ""

    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""
    langfuse_host: str = "https://cloud.langfuse.com"

    n8n_review_webhook_url: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
