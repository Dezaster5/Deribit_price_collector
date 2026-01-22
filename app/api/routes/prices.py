from __future__ import annotations

from datetime import date as date_type, datetime, time, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.repositories import price_repository
from app.schemas import PriceOut
from app.services.price_service import ensure_supported_ticker
from app.utils.time import to_unix

router = APIRouter(tags=["prices"])


@router.get("/prices", response_model=list[PriceOut])
def get_prices(
    ticker: str = Query(..., description="Currency ticker, e.g. btc_usd"),
    db: Session = Depends(get_db),
) -> list[PriceOut]:
    try:
        normalized = ensure_supported_ticker(ticker)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return price_repository.get_all_by_ticker(db, normalized)


@router.get("/prices/last", response_model=PriceOut)
def get_last_price(
    ticker: str = Query(..., description="Currency ticker, e.g. btc_usd"),
    db: Session = Depends(get_db),
) -> PriceOut:
    try:
        normalized = ensure_supported_ticker(ticker)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    item = price_repository.get_last_by_ticker(db, normalized)
    if not item:
        raise HTTPException(status_code=404, detail="Price not found")
    return item


@router.get("/prices/by-date", response_model=list[PriceOut])
def get_prices_by_date(
    ticker: str = Query(..., description="Currency ticker, e.g. btc_usd"),
    date_value: date_type | None = Query(
        None, alias="date", description="Filter by date (YYYY-MM-DD) in UTC"
    ),
    date_from: datetime | None = Query(
        None, description="Filter start datetime (ISO 8601) in UTC"
    ),
    date_to: datetime | None = Query(
        None, description="Filter end datetime (ISO 8601) in UTC"
    ),
    db: Session = Depends(get_db),
) -> list[PriceOut]:
    try:
        normalized = ensure_supported_ticker(ticker)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if date_value:
        start_dt = datetime.combine(date_value, time.min, tzinfo=timezone.utc)
        end_dt = datetime.combine(date_value, time.max, tzinfo=timezone.utc)
    else:
        if date_from is None and date_to is None:
            raise HTTPException(
                status_code=400,
                detail="Provide date, date_from, or date_to for filtering.",
            )
        start_dt = date_from or datetime(1970, 1, 1, tzinfo=timezone.utc)
        end_dt = date_to or datetime.now(timezone.utc)

    start_ts = to_unix(start_dt)
    end_ts = to_unix(end_dt)
    if end_ts < start_ts:
        raise HTTPException(status_code=400, detail="date_to must be after date_from")

    return price_repository.get_by_date_range(db, normalized, start_ts, end_ts)
