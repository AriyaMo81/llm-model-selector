"""Application settings loaded from environment / .env."""

from __future__ import annotations

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "LLM Model Selector"
    app_version: str = "0.1.0"
    debug: bool = False

    cors_origins: list[str] = Field(
        default=["http://localhost:5173", "http://localhost:8501"]
    )

    ollama_base_url: str = "http://localhost:11434"
    ollama_timeout: float = 2.0

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


settings = Settings()