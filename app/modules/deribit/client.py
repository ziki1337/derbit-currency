from abc import ABC, abstractmethod
import asyncio
import logging
import aiohttp

from app.core.domain_exceptions import DeribitApiError
from app.modules.deribit.dto import DeribitIndexPrice

logger = logging.getLogger(__name__)


class IDeribitClient(ABC):
    @abstractmethod
    async def get_index_price(self, ticker: str) -> DeribitIndexPrice: ...


class DeribitClient(IDeribitClient):
    def __init__(self, base_url: str, max_retries: int = 3, retry_delay: float = 1.0):
        self._base_url = base_url
        self._max_retries = max_retries
        self._retry_delay = retry_delay

    async def get_index_price(self, ticker: str) -> DeribitIndexPrice:
        url = f"{self._base_url}/public/get_index_price"
        params = {"index_name": ticker}
        last_error: Exception | None = None
        for attempt in range(1, self._max_retries + 1):
            try:
                async with aiohttp.ClientSession() as session:
                    async with session.get(url, params=params) as response:
                        response.raise_for_status()
                        data = await response.json()
                        result = data["result"]
                        return DeribitIndexPrice(
                            ticker=ticker,
                            price=float(result["index_price"]),
                        )
            except (aiohttp.ClientError, asyncio.TimeoutError, KeyError, ValueError) as exc:
                last_error = exc
                logger.warning(
                    "Failed to fetch index price for %s (attempt %d/%d): %s",
                    ticker,
                    attempt,
                    self._max_retries,
                    exc,
                )
                if attempt < self._max_retries:
                    await asyncio.sleep(self._retry_delay * attempt)
        raise DeribitApiError(ticker, f"failed after {self._max_retries} attempts: {last_error}") from last_error
