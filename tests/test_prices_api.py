import os
from datetime import datetime, timezone
from decimal import Decimal

os.environ.setdefault("DATABASE_URL", "sqlite:///./test.db")
os.environ.setdefault("CELERY_BROKER_URL", "memory://")
os.environ.setdefault("CELERY_RESULT_BACKEND", "rpc://")

from fastapi.testclient import TestClient

from app.db.session import SessionLocal, init_db
from app.repositories import price_repository
from app.main import create_app


app = create_app()
client = TestClient(app)


def setup_module(module):
    init_db()


def test_get_last_price_not_found():
    response = client.get("/prices/last", params={"ticker": "btc_usd"})
    assert response.status_code == 404


def test_get_prices_by_date():
    ts = int(datetime(2025, 1, 1, 12, 0, tzinfo=timezone.utc).timestamp())
    with SessionLocal() as db:
        price_repository.add_price(db, "btc_usd", Decimal("42000.0"), ts)
        db.commit()

    response = client.get(
        "/prices/by-date",
        params={
            "ticker": "btc_usd",
            "date": "2025-01-01",
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert len(payload) == 1
    assert payload[0]["ticker"] == "btc_usd"
