import asyncio
import logging
import time

from app.core.config import settings
from app.core.domain_exceptions import DeribitApiError
from app.database.session import async_session_maker
from app.modules.deribit.client import DeribitClient
from app.modules.prices.repository import SqlAlchemyPricesRepository
from app.modules.prices.service import PricesService
from app.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(name="app.tasks.fetch_prices.fetch_prices_task")
def fetch_prices_task() -> None:
    asyncio.run(_fetch_prices())


async def _fetch_prices() -> None:
    client = DeribitClient(base_url=settings.deribit_api_url)
    first_error: DeribitApiError | None = None
    async with async_session_maker() as session:
        repository = SqlAlchemyPricesRepository(session)
        service = PricesService(repository)
        tickers = await service.get_active_tickers()
        for ticker in tickers:
            try:
                index_price = await client.get_index_price(ticker)
            except DeribitApiError as exc:
                logger.exception("Failed to fetch index price for %s", ticker)
                if first_error is None:
                    first_error = exc
                continue

            await service.save_price(
                ticker=ticker,
                price=index_price.price,
                timestamp=int(time.time()),
            )
            await session.commit()

    if first_error is not None:
        raise first_error