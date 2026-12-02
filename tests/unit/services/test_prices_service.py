import pytest
from datetime import date, datetime
from unittest.mock import AsyncMock, MagicMock

from app.modules.prices.domain import Price
from app.modules.prices.service import PricesService
from app.core.domain_exceptions import PriceNotFoundError, PriceDateNotFoundError
from app.modules.prices.repository import PricesRepository


class TestPricesService:
    @pytest.fixture
    def mock_repository(self) -> MagicMock:
        repo = MagicMock(spec=PricesRepository)
        repo.find_all_by_ticker = AsyncMock()
        repo.find_last_by_ticker = AsyncMock()
        repo.find_by_ticker_and_date = AsyncMock()
        repo.save_price = AsyncMock()
        repo.get_active_tickers = AsyncMock()
        return repo

    @pytest.fixture
    def service(self, mock_repository: MagicMock) -> PricesService:
        return PricesService(repository=mock_repository)

    @pytest.fixture
    def sample_price(self) -> Price:
        return Price(
            ticker="btc_usd",
            price=60000.50,
            timestamp=1796149260,
            created_at=datetime(2026, 12, 1, 12, 0, 0),
        )

    async def test_get_all_returns_prices(
        self, service: PricesService, mock_repository: MagicMock, sample_price: Price
    ) -> None:
        mock_repository.find_all_by_ticker.return_value = [sample_price]

        result = await service.get_all("btc_usd")

        assert result == [sample_price]
        mock_repository.find_all_by_ticker.assert_awaited_once_with("btc_usd")

    async def test_get_all_returns_empty_list(
        self, service: PricesService, mock_repository: MagicMock
    ) -> None:
        mock_repository.find_all_by_ticker.return_value = []

        result = await service.get_all("btc_usd")

        assert result == []
        mock_repository.find_all_by_ticker.assert_awaited_once_with("btc_usd")

    async def test_get_last_returns_price(
        self, service: PricesService, mock_repository: MagicMock, sample_price: Price
    ) -> None:
        mock_repository.find_last_by_ticker.return_value = sample_price

        result = await service.get_last("btc_usd")

        assert result == sample_price
        mock_repository.find_last_by_ticker.assert_awaited_once_with("btc_usd")

    async def test_get_last_raises_when_not_found(
        self, service: PricesService, mock_repository: MagicMock
    ) -> None:
        mock_repository.find_last_by_ticker.return_value = None

        with pytest.raises(PriceNotFoundError) as exc_info:
            await service.get_last("unknown_ticker")

        assert exc_info.value.ticker == "unknown_ticker"
        mock_repository.find_last_by_ticker.assert_awaited_once_with("unknown_ticker")

    async def test_get_by_date_returns_prices(
        self, service: PricesService, mock_repository: MagicMock, sample_price: Price
    ) -> None:
        filter_date = date(2026, 12, 1)
        mock_repository.find_by_ticker_and_date.return_value = [sample_price]

        result = await service.get_by_date("btc_usd", filter_date)

        assert result == [sample_price]
        mock_repository.find_by_ticker_and_date.assert_awaited_once_with("btc_usd", filter_date)

    async def test_get_by_date_raises_when_not_found(
        self, service: PricesService, mock_repository: MagicMock
    ) -> None:
        filter_date = date(2026, 12, 1)
        mock_repository.find_by_ticker_and_date.return_value = []

        with pytest.raises(PriceDateNotFoundError) as exc_info:
            await service.get_by_date("btc_usd", filter_date)

        assert exc_info.value.ticker == "btc_usd"
        assert exc_info.value.filter_date == filter_date.isoformat()
        mock_repository.find_by_ticker_and_date.assert_awaited_once_with("btc_usd", filter_date)

    async def test_save_price_delegates_to_repository(
        self, service: PricesService, mock_repository: MagicMock
    ) -> None:
        await service.save_price("btc_usd", 60000.50, 1796149260)

        mock_repository.save_price.assert_awaited_once_with("btc_usd", 60000.50, 1796149260)

    async def test_get_active_tickers_delegates_to_repository(
        self, service: PricesService, mock_repository: MagicMock
    ) -> None:
        mock_repository.get_active_tickers.return_value = ["btc_usd", "eth_usd"]

        result = await service.get_active_tickers()

        assert result == ["btc_usd", "eth_usd"]
        mock_repository.get_active_tickers.assert_awaited_once_with()
