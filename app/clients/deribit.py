from __future__ import annotations

import asyncio
from decimal import Decimal
from typing import Iterable

import aiohttp

from app.core.config import get_settings

settings = get_settings()


class DeribitClient:
    def __init__(
        self,
        base_url: str | None = None,
        timeout_seconds: float = 15.0,
        retries: int = 3,
        backoff_seconds: float = 0.5,
    ) -> None:
        self.base_url = (base_url or settings.deribit_base_url).rstrip("/")
        self.timeout = aiohttp.ClientTimeout(total=timeout_seconds)
        self.retries = retries
        self.backoff_seconds = backoff_seconds

    async def get_index_price(self, session: aiohttp.ClientSession, index_name: str) -> Decimal:
        url = f"{self.base_url}/api/v2/public/get_index_price"
        last_error: Exception | None = None
        for attempt in range(self.retries + 1):
            try:
                async with session.get(url, params={"index_name": index_name}) as response:
                    response.raise_for_status()
                    payload = await response.json()
                result = payload.get("result") or {}
                price = result.get("index_price")
                if price is None:
                    raise ValueError(f"No index_price in response for {index_name}: {payload}")
                return Decimal(str(price))
            except (aiohttp.ClientError, asyncio.TimeoutError, ValueError) as exc:
                last_error = exc
                if attempt < self.retries:
                    await asyncio.sleep(self.backoff_seconds * (2**attempt))
                    continue
                raise
        raise last_error if last_error else RuntimeError("Unknown error")

    async def get_index_prices(self, index_names: Iterable[str]) -> dict[str, Decimal]:
        async with aiohttp.ClientSession(timeout=self.timeout) as session:
            tasks = [self.get_index_price(session, name) for name in index_names]
            results = await asyncio.gather(*tasks, return_exceptions=True)
        prices: dict[str, Decimal] = {}
        for name, result in zip(index_names, results, strict=False):
            if isinstance(result, Exception):
                continue
            prices[name] = result
        return prices
