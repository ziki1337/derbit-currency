from datetime import date
from typing import List, Optional
from app.core.domain_exceptions import PriceNotFoundError, PriceDateNotFoundError
from app.modules.prices.domain import Price
from app.modules.prices.repository import PricesRepository


class PricesService:
    def __init__(self, repository: PricesRepository):
        self._repository = repository

    async def get_all(self, ticker: str) -> List[Price]:
        return await self._repository.find_all_by_ticker(ticker)

    async def get_last(self, ticker: str) -> Price:
        price = await self._repository.find_last_by_ticker(ticker)
        if price is None:
            raise PriceNotFoundError(ticker)
        return price

    async def get_by_date(self, ticker: str, filter_date: date) -> List[Price]:
        prices = await self._repository.find_by_ticker_and_date(ticker, filter_date)
        if not prices:
            raise PriceDateNotFoundError(ticker, filter_date.isoformat())
        return prices

    async def save_price(self, ticker: str, price: float, timestamp: int) -> None:
        await self._repository.save_price(ticker, price, timestamp)

    async def get_active_tickers(self) -> List[str]:
        return await self._repository.get_active_tickers()
