"""
Application Configuration.

Uses Pydantic BaseSettings to load environment variables from .env files.
Supports a DEVELOP_MODE toggle that forces gemini-3.5-flash for zero API costs.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "Automated CV Tailor"
    debug: bool = False

    # Environment Mode
    # When True, all LLM calls route to gemini-3.5-flash (free tier).
    develop_mode: bool = True

    # LLM Configuration
    # Overridden to gemini-3.5-flash automatically if develop_mode is True.
    llm_model_dev: str = "gemini/gemini-2.0-flash"
    llm_model_prod: str = "gemini/gemini-1.5-pro"
    google_api_key: str = ""

    # Redis
    redis_url: str = "redis://redis:6379/0"
    task_ttl_seconds: int = 3600  # 1 hour

    # LemonSqueezy
    lemonsqueezy_webhook_secret: str = ""

    @property
    def active_llm_model(self) -> str:
        """Returns the LLM model to use based on the current environment mode."""
        return self.llm_model_dev if self.develop_mode else self.llm_model_prod


@lru_cache
def get_settings() -> Settings:
    """Singleton settings instance, injected via FastAPI Depends()."""
    return Settings()
