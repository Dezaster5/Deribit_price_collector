from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class PriceOut(BaseModel):
    ticker: str
    price: Decimal
    ts: int

    model_config = ConfigDict(from_attributes=True)
