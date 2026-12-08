"""Runtime configuration loaded from the environment."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Process settings.

    The mock LLM and mock research providers are the defaults so the app
    runs with no API keys. Select a live model with ``LLM_PROVIDER``.
    """

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    llm_provider: str = "mock"
    llm_model: str = ""
    llm_api_key: str = ""
    llm_base_url: str = ""
    research_provider: str = "mock"
    database_url: str = "sqlite:///./data/debate.db"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    llm_timeout_seconds: float = Field(default=60.0, gt=0)

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
