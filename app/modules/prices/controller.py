from datetime import date
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_session
from app.modules.prices.repository import SqlAlchemyPricesRepository
from app.modules.prices.service import PricesService
from app.modules.prices.dto.query import TickerQuery, PriceDateFilterQuery
from app.modules.prices.dto.response import PriceItem, PriceListResponse, PriceLastResponse
from app.core.domain_exceptions import PriceNotFoundError, PriceDateNotFoundError
from app.core.cache import CacheBackend, get_cache

router = APIRouter(prefix="/prices", tags=["Prices"])


async def get_price_repository(
    session: AsyncSession = Depends(get_session),
) -> SqlAlchemyPricesRepository:
    return SqlAlchemyPricesRepository(session)


async def get_price_service(
    repo: SqlAlchemyPricesRepository = Depends(get_price_repository),
) -> PricesService:
    return PricesService(repo)


def cache_key(endpoint: str, ticker: str, date_str: str | None = None) -> str:
    if date_str:
        return f"prices:{endpoint}:{ticker}:{date_str}"
    return f"prices:{endpoint}:{ticker}"


@router.get("/all", response_model=PriceListResponse)
async def get_all_prices(
    query: TickerQuery = Depends(),
    service: PricesService = Depends(get_price_service),
    cache: CacheBackend = Depends(get_cache),
):
    key = cache_key("all", query.ticker)
    cached = await cache.get(key)
    if cached is not None:
        return PriceListResponse(**cached)

    prices = await service.get_all(query.ticker)
    items = [
        PriceItem(
            ticker=p.ticker,
            price=p.price,
            timestamp=p.timestamp,
            created_at=p.created_at,
        )
        for p in prices
    ]
    response = PriceListResponse(items=items)
    await cache.set(key, response.model_dump(mode="json"))
    return response


@router.get("/last", response_model=PriceLastResponse)
async def get_last_price(
    query: TickerQuery = Depends(),
    service: PricesService = Depends(get_price_service),
    cache: CacheBackend = Depends(get_cache),
):
    key = cache_key("last", query.ticker)
    cached = await cache.get(key)
    if cached is not None:
        print("Используем кэш")
        item = PriceItem(**cached["item"]) if cached.get("item") else None
        return PriceLastResponse(item=item)

    try:
        print("Используем бдшку")
        price = await service.get_last(query.ticker)
    except PriceNotFoundError as exc:
        return JSONResponse(status_code=404, content={"error": str(exc)})
    response = PriceLastResponse(
        item=PriceItem(
            ticker=price.ticker,
            price=price.price,
            timestamp=price.timestamp,
            created_at=price.created_at,
        )
    )
    await cache.set(key, response.model_dump(mode="json"))
    return response


@router.get("/date", response_model=PriceListResponse)
async def get_prices_by_date(
    query: PriceDateFilterQuery = Depends(),
    service: PricesService = Depends(get_price_service),
    cache: CacheBackend = Depends(get_cache),
):
    key = cache_key("date", query.ticker, query.filter_date.isoformat())
    cached = await cache.get(key)
    if cached is not None:
        return PriceListResponse(**cached)

    try:
        prices = await service.get_by_date(query.ticker, query.filter_date)
    except PriceDateNotFoundError as exc:
        return JSONResponse(status_code=404, content={"error": str(exc)})
    items = [
        PriceItem(
            ticker=p.ticker,
            price=p.price,
            timestamp=p.timestamp,
            created_at=p.created_at,
        )
        for p in prices
    ]
    response = PriceListResponse(items=items)
    await cache.set(key, response.model_dump(mode="json"))
    return response

