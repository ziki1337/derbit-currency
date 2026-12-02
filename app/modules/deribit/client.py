from abc import ABC, abstractmethod
import aiohttp

from app.modules.deribit.dto import DeribitIndexPrice


class IDeribitClient(ABC):
    @abstractmethod
    async def get_index_price(self, ticker: str) -> DeribitIndexPrice: ...


class DeribitClient(IDeribitClient):
    def __init__(self, base_url: str):
        self._base_url = base_url

    async def get_index_price(self, ticker: str) -> DeribitIndexPrice:
        url = f"{self._base_url}/public/get_index_price"
        params = {"index_name": ticker}
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                response.raise_for_status()
                data = await response.json()
                result = data["result"]
                return DeribitIndexPrice(
                    ticker=ticker,
                    price=float(result["index_price"]),
                )
