from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "My Little Corner"
    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5433/exchange_rates"
    request_timeout_seconds: int = 20
    default_backfill_days: int = 30

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
