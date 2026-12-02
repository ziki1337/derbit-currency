import asyncio
import time

from app.tasks.celery_app import celery_app
from app.modules.deribit.client import DeribitClient
from app.modules.prices.repository import SqlAlchemyPricesRepository
from app.modules.prices.service import PricesService
from app.database.session import async_session_maker, engine
from app.core.config import settings


@celery_app.task(name="app.tasks.fetch_prices.fetch_prices_task")
def fetch_prices_task() -> None:
    asyncio.run(_fetch_prices())


async def _fetch_prices() -> None:
    client = DeribitClient(base_url=settings.deribit_api_url)
    timestamp = int(time.time())
    try:
        async with async_session_maker() as session:
            repository = SqlAlchemyPricesRepository(session)
            service = PricesService(repository)
            for ticker in ("btc_usd", "eth_usd"):
                index_price = await client.get_index_price(ticker)
                await service.save_price(
                    ticker=ticker,
                    price=index_price.price,
                    timestamp=timestamp,
                )
                await session.commit()
    finally:
        await engine.dispose()