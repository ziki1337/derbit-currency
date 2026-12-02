from unittest.mock import AsyncMock, MagicMock

import pytest

from app.core.domain_exceptions import DeribitApiError
from app.modules.deribit.dto import DeribitIndexPrice
from app.tasks import fetch_prices


@pytest.fixture
def fetch_dependencies(monkeypatch: pytest.MonkeyPatch) -> tuple[MagicMock, MagicMock, MagicMock]:
    session = MagicMock()
    session.commit = AsyncMock()
    session_context = MagicMock()
    session_context.__aenter__ = AsyncMock(return_value=session)
    session_context.__aexit__ = AsyncMock(return_value=False)

    client = MagicMock()
    client.get_index_price = AsyncMock()
    service = MagicMock()
    service.get_active_tickers = AsyncMock(return_value=["btc_usd", "eth_usd"])
    service.save_price = AsyncMock()

    monkeypatch.setattr(fetch_prices, "async_session_maker", lambda: session_context)
    monkeypatch.setattr(fetch_prices, "DeribitClient", MagicMock(return_value=client))
    monkeypatch.setattr(fetch_prices, "SqlAlchemyPricesRepository", MagicMock())
    monkeypatch.setattr(fetch_prices, "PricesService", MagicMock(return_value=service))

    return client, service, session


@pytest.mark.asyncio
async def test_fetch_prices_continues_after_deribit_error(
    fetch_dependencies: tuple[MagicMock, MagicMock, MagicMock],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client, service, session = fetch_dependencies
    error = DeribitApiError("btc_usd", "request failed")
    client.get_index_price.side_effect = [
        error,
        DeribitIndexPrice(ticker="eth_usd", price=2000.0),
    ]
    monkeypatch.setattr(fetch_prices.time, "time", lambda: 1_700_000_000)

    with pytest.raises(DeribitApiError) as exc_info:
        await fetch_prices._fetch_prices()

    assert exc_info.value is error
    assert [call.args[0] for call in client.get_index_price.await_args_list] == [
        "btc_usd",
        "eth_usd",
    ]
    service.save_price.assert_awaited_once_with(
        ticker="eth_usd",
        price=2000.0,
        timestamp=1_700_000_000,
    )
    session.commit.assert_awaited_once_with()


@pytest.mark.asyncio
async def test_fetch_prices_timestamps_each_price_after_fetch(
    fetch_dependencies: tuple[MagicMock, MagicMock, MagicMock],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    client, service, session = fetch_dependencies
    events: list[str] = []
    timestamps = iter([1_700_000_000, 1_700_000_060])

    async def fetch_index_price(ticker: str) -> DeribitIndexPrice:
        events.append(f"fetch:{ticker}")
        return DeribitIndexPrice(ticker=ticker, price=100.0)

    def get_current_timestamp() -> int:
        events.append("time")
        return next(timestamps)

    async def save_price(*, ticker: str, price: float, timestamp: int) -> None:
        events.append(f"save:{ticker}:{timestamp}")

    async def commit() -> None:
        events.append("commit")

    client.get_index_price.side_effect = fetch_index_price
    service.save_price.side_effect = save_price
    session.commit.side_effect = commit
    monkeypatch.setattr(fetch_prices.time, "time", get_current_timestamp)

    await fetch_prices._fetch_prices()

    assert events == [
        "fetch:btc_usd",
        "time",
        "save:btc_usd:1700000000",
        "commit",
        "fetch:eth_usd",
        "time",
        "save:eth_usd:1700000060",
        "commit",
    ]
