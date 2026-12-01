from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.core.config import settings
from app.database.session import engine
from app.database.base import Base
from app.modules.health.controller import router as health_router
from app.modules.prices.controller import router as prices_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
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



