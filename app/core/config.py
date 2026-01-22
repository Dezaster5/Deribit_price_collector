from __future__ import annotations

from functools import lru_cache
from typing import Set

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "deribit-prices"
    database_url: str = "postgresql+psycopg2://postgres:postgres@db:5432/deribit"
    celery_broker_url: str = "redis://redis:6379/0"
    celery_result_backend: str = "redis://redis:6379/0"
    deribit_base_url: str = "https://www.deribit.com"
    tickers: str = "btc_usd,eth_usd"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def supported_tickers(self) -> Set[str]:
        return {t.strip().lower() for t in self.tickers.split(",") if t.strip()}


@lru_cache
def get_settings() -> Settings:
    return Settings()
