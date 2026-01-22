from __future__ import annotations

from sqlalchemy import BigInteger, Column, Integer, Numeric, String

from app.db.base import Base


class Price(Base):
    __tablename__ = "prices"

    id = Column(Integer, primary_key=True)
    ticker = Column(String(20), index=True, nullable=False)
    price = Column(Numeric(18, 8), nullable=False)
    ts = Column(BigInteger, index=True, nullable=False)
