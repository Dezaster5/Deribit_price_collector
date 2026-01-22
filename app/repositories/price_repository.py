from __future__ import annotations

from decimal import Decimal

from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.db.models import Price


def add_price(db: Session, ticker: str, price: Decimal, ts: int) -> Price:
    item = Price(ticker=ticker, price=price, ts=ts)
    db.add(item)
    return item


def get_all_by_ticker(db: Session, ticker: str) -> list[Price]:
    return (
        db.query(Price)
        .filter(Price.ticker == ticker)
        .order_by(Price.ts.asc())
        .all()
    )


def get_last_by_ticker(db: Session, ticker: str) -> Price | None:
    return (
        db.query(Price)
        .filter(Price.ticker == ticker)
        .order_by(desc(Price.ts))
        .first()
    )


def get_by_date_range(db: Session, ticker: str, start_ts: int, end_ts: int) -> list[Price]:
    return (
        db.query(Price)
        .filter(Price.ticker == ticker, Price.ts >= start_ts, Price.ts <= end_ts)
        .order_by(Price.ts.asc())
        .all()
    )
