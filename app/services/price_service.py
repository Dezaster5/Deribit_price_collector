from __future__ import annotations

from app.core.config import get_settings

settings = get_settings()


def normalize_ticker(ticker: str) -> str:
    return ticker.strip().lower()


def ensure_supported_ticker(ticker: str) -> str:
    normalized = normalize_ticker(ticker)
    if normalized not in settings.supported_tickers:
        supported = ", ".join(sorted(settings.supported_tickers))
        raise ValueError(f"Unsupported ticker '{ticker}'. Supported: {supported}.")
    return normalized
