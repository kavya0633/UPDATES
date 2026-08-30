"""
Application configuration.

Loads settings from environment variables (see .env.example at the repo root).
Separate config classes exist for development / testing / production so the
same codebase can be deployed safely in different environments.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class BaseAppSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # ---- Core ----
    APP_NAME: str = "UPDATES"
    APP_TAGLINE: str = "Real Time. Verified."
    ENVIRONMENT: Literal["development", "testing", "production"] = "development"
    LOG_LEVEL: str = "INFO"
    API_V1_PREFIX: str = "/api/v1"

    # ---- Data ingestion mode: mock | replay | live ----
    DATA_MODE: Literal["mock", "replay", "live"] = "mock"
    DEMO_TOPIC: str = "reservation-protest"

    # ---- Database ----
    DATABASE_URL: str = "postgresql+asyncpg://updates:updates@postgres:5432/updates"
    DATABASE_URL_SYNC: str = "postgresql+psycopg2://updates:updates@postgres:5432/updates"

    # ---- Redis ----
    REDIS_URL: str = "redis://redis:6379/0"

    # ---- CORS ----
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    # ---- ML ----
    MODEL_DEVICE: Literal["cpu", "cuda"] = "cpu"

    # ---- Platform credentials (all optional; features degrade gracefully) ----
    X_API_KEY: str = ""
    X_API_SECRET: str = ""
    X_BEARER_TOKEN: str = ""

    REDDIT_CLIENT_ID: str = ""
    REDDIT_CLIENT_SECRET: str = ""
    REDDIT_USER_AGENT: str = "updates-sih/0.1"

    YOUTUBE_API_KEY: str = ""

    TELEGRAM_API_ID: str = ""
    TELEGRAM_API_HASH: str = ""
    TELEGRAM_BOT_TOKEN: str = ""

    META_ACCESS_TOKEN: str = ""
    META_APP_ID: str = ""
    META_APP_SECRET: str = ""

    # ---- LLM (used only for the insight-generation layer; never for raw stats) ----
    LLM_PROVIDER: Literal["openai", "anthropic", "none"] = "none"
    OPENAI_API_KEY: str = ""
    ANTHROPIC_API_KEY: str = ""

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]

    @property
    def platform_status(self) -> dict[str, str]:
        """Best-effort static credential check used by /health and the status page.

        NOTE: this only tells you whether *credentials are present*, not whether
        the live API call would actually succeed. In LIVE mode the ingestion
        adapters perform the real connectivity check.
        """
        def has(*vals: str) -> bool:
            return all(bool(v) for v in vals)

        if self.DATA_MODE != "live":
            return {p: "MOCK" if self.DATA_MODE == "mock" else "REPLAY" for p in
                    ["x", "reddit", "youtube", "telegram", "instagram", "facebook"]}

        return {
            "x": "CONNECTED" if has(self.X_BEARER_TOKEN) else "DISCONNECTED",
            "reddit": "CONNECTED" if has(self.REDDIT_CLIENT_ID, self.REDDIT_CLIENT_SECRET) else "DISCONNECTED",
            "youtube": "CONNECTED" if has(self.YOUTUBE_API_KEY) else "DISCONNECTED",
            "telegram": "CONNECTED" if has(self.TELEGRAM_BOT_TOKEN) else "DISCONNECTED",
            "instagram": "LIMITED" if has(self.META_ACCESS_TOKEN) else "DISCONNECTED",
            "facebook": "LIMITED" if has(self.META_ACCESS_TOKEN) else "DISCONNECTED",
        }


class DevelopmentSettings(BaseAppSettings):
    ENVIRONMENT: Literal["development", "testing", "production"] = "development"
    LOG_LEVEL: str = "DEBUG"


class TestingSettings(BaseAppSettings):
    ENVIRONMENT: Literal["development", "testing", "production"] = "testing"
    DATABASE_URL: str = "postgresql+asyncpg://updates:updates@postgres:5432/updates_test"
    DATA_MODE: Literal["mock", "replay", "live"] = "mock"


class ProductionSettings(BaseAppSettings):
    ENVIRONMENT: Literal["development", "testing", "production"] = "production"
    LOG_LEVEL: str = "WARNING"


@lru_cache
def get_settings() -> BaseAppSettings:
    import os

    env = os.getenv("ENVIRONMENT", "development").lower()
    if env == "production":
        return ProductionSettings()
    if env == "testing":
        return TestingSettings()
    return DevelopmentSettings()


settings = get_settings()
