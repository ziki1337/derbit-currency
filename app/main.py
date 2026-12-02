from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.core.config import settings
from app.database.session import engine, async_session_maker
from app.database.base import Base
from app.modules.health.controller import router as health_router
from app.modules.prices.controller import router as prices_router
from app.modules.prices.repository import SqlAlchemyPricesRepository
from app.models.tracked_ticker import TrackedTicker


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session_maker() as session:
        repo = SqlAlchemyPricesRepository(session)
        existing = await repo.get_active_tickers()
        if not existing:
            session.add(TrackedTicker(ticker="btc_usd", is_active=True))
            session.add(TrackedTicker(ticker="eth_usd", is_active=True))
            await session.commit()

    yield
    await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Deribit cryptocurrency price tracker API",
    lifespan=lifespan,
)

app.include_router(health_router)
app.include_router(prices_router)



