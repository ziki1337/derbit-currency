import pytest
from datetime import date, datetime
from unittest.mock import AsyncMock, MagicMock

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.price import Price as PriceORM
from app.models.tracked_ticker import TrackedTicker
from app.modules.prices.repository import SqlAlchemyPricesRepository
from app.modules.prices.domain import Price


class TestSqlAlchemyPricesRepository:
    @pytest.fixture
    def mock_session(self) -> MagicMock:
        session = MagicMock(spec=AsyncSession)
        session.execute = AsyncMock()
        return session

    @pytest.fixture
    def repository(self, mock_session: MagicMock) -> SqlAlchemyPricesRepository:
        return SqlAlchemyPricesRepository(session=mock_session)

    def test_save_price_adds_orm_object(
        self, repository: SqlAlchemyPricesRepository, mock_session: MagicMock
    ) -> None:
        import asyncio

        asyncio.run(repository.save_price("btc_usd", 60000.50, 1796149260))

        mock_session.add.assert_called_once()
        added_obj = mock_session.add.call_args[0][0]
        assert isinstance(added_obj, PriceORM)
        assert added_obj.ticker == "btc_usd"
        assert added_obj.price == 60000.50
        assert added_obj.timestamp == 1796149260

    async def test_find_all_by_ticker_maps_to_domain(
        self, repository: SqlAlchemyPricesRepository, mock_session: MagicMock
    ) -> None:
        mock_row = MagicMock()
        mock_row.ticker = "btc_usd"
        mock_row.price = 60000.50
        mock_row.timestamp = 1796149260
        mock_row.created_at = datetime(2026, 12, 1, 12, 0, 0)

        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = [mock_row]
        mock_session.execute.return_value = mock_result

        result = await repository.find_all_by_ticker("btc_usd")

        assert len(result) == 1
        assert result[0].ticker == "btc_usd"
        assert result[0].price == 60000.50
        assert result[0].timestamp == 1796149260

    async def test_find_last_by_ticker_returns_none_when_empty(
        self, repository: SqlAlchemyPricesRepository, mock_session: MagicMock
    ) -> None:
        mock_result = MagicMock()
        mock_result.scalars.return_value.first.return_value = None
        mock_session.execute.return_value = mock_result

        result = await repository.find_last_by_ticker("unknown")

        assert result is None

    async def test_get_active_tickers_returns_list(
        self, repository: SqlAlchemyPricesRepository, mock_session: MagicMock
    ) -> None:
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = ["btc_usd", "eth_usd"]
        mock_session.execute.return_value = mock_result

        result = await repository.get_active_tickers()

        assert result == ["btc_usd", "eth_usd"]
