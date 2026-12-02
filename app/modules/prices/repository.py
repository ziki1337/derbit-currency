from abc import ABC, abstractmethod
from datetime import date
from typing import List, Optional
from sqlalchemy import select, cast, Date
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.price import Price as PriceORM
from app.models.tracked_ticker import TrackedTicker
from app.modules.prices.domain import Price


class PricesRepository(ABC):
    @abstractmethod
    async def find_all_by_ticker(self, ticker: str) -> List[Price]: ...

    @abstractmethod
    async def find_last_by_ticker(self, ticker: str) -> Optional[Price]: ...

    @abstractmethod
    async def find_by_ticker_and_date(self, ticker: str, filter_date: date) -> List[Price]: ...

    @abstractmethod
    async def save_price(self, ticker: str, price: float, timestamp: int) -> None: ...

    @abstractmethod
    async def get_active_tickers(self) -> List[str]: ...


class SqlAlchemyPricesRepository(PricesRepository):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def find_all_by_ticker(self, ticker: str) -> List[Price]:
        result = await self._session.execute(
            select(PriceORM)
            .where(PriceORM.ticker == ticker)
            .order_by(PriceORM.timestamp.desc())
        )
        rows = result.scalars().all()
        return [
            Price(
                ticker=row.ticker,
                price=float(row.price),
                timestamp=row.timestamp,
                created_at=row.created_at,
            )
            for row in rows
        ]

    async def find_last_by_ticker(self, ticker: str) -> Optional[Price]:
        result = await self._session.execute(
            select(PriceORM)
            .where(PriceORM.ticker == ticker)
            .order_by(PriceORM.timestamp.desc())
            .limit(1)
        )
        row = result.scalars().first()
        if row is None:
            return None
        return Price(
            ticker=row.ticker,
            price=float(row.price),
            timestamp=row.timestamp,
            created_at=row.created_at,
        )

    async def find_by_ticker_and_date(self, ticker: str, filter_date: date) -> List[Price]:
        result = await self._session.execute(
            select(PriceORM)
            .where(PriceORM.ticker == ticker)
            .where(cast(PriceORM.created_at, Date) == filter_date)
            .order_by(PriceORM.timestamp.desc())
        )
        rows = result.scalars().all()
        return [
            Price(
                ticker=row.ticker,
                price=float(row.price),
                timestamp=row.timestamp,
                created_at=row.created_at,
            )
            for row in rows
        ]

    async def save_price(self, ticker: str, price: float, timestamp: int) -> None:
        self._session.add(
            PriceORM(ticker=ticker, price=price, timestamp=timestamp)
        )

    async def get_active_tickers(self) -> List[str]:
        result = await self._session.execute(
            select(TrackedTicker.ticker).where(TrackedTicker.is_active == True)
        )
        return result.scalars().all()
