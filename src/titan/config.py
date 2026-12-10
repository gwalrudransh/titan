"""Application settings loaded from the environment or a local .env file."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "postgresql+psycopg://titan:titan@localhost:5432/titan"
    test_database_url: str = "postgresql+psycopg://titan:titan@localhost:5432/titan_test"
    log_level: str = "INFO"


@lru_cache
def get_settings() -> Settings:
    return Settings()
