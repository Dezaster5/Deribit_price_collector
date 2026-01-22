from __future__ import annotations

import asyncio
import time
from decimal import Decimal

from app.clients.deribit import DeribitClient
from app.core.config import get_settings
from app.db.session import SessionLocal
from app.repositories import price_repository
from app.tasks.celery_app import celery_app

settings = get_settings()


async def _fetch_prices() -> dict[str, Decimal]:
    client = DeribitClient()
    tickers = sorted(settings.supported_tickers)
    return await client.get_index_prices(tickers)


@celery_app.task(name="app.tasks.fetch_prices.fetch_prices")
def fetch_prices() -> int:
    prices = asyncio.run(_fetch_prices())
    if not prices:
        return 0

    ts = int(time.time())
    with SessionLocal() as db:
        for ticker, price in prices.items():
            price_repository.add_price(db, ticker, price, ts)
        db.commit()

    return len(prices)
