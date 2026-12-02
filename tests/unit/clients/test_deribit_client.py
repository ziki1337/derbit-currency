from unittest.mock import AsyncMock, MagicMock, patch

import aiohttp
import pytest

from app.core.domain_exceptions import DeribitApiError
from app.modules.deribit.client import DeribitClient
from app.modules.deribit.dto import DeribitIndexPrice


class _AsyncContextManagerMock:
    def __init__(self, return_value):
        self._return_value = return_value

    async def __aenter__(self):
        return self._return_value

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        return False


class TestDeribitClient:
    @pytest.fixture
    def client(self) -> DeribitClient:
        return DeribitClient(
            base_url="https://www.deribit.com/api/v2",
            max_retries=3,
            retry_delay=0.1,
        )

    @pytest.fixture
    def mock_response(self) -> MagicMock:
        response = MagicMock()
        response.raise_for_status = MagicMock()
        response.json = AsyncMock()
        return response

    @pytest.fixture
    def mock_session(self, mock_response: MagicMock) -> MagicMock:
        session = MagicMock()
        session.__aenter__ = AsyncMock(return_value=session)
        session.__aexit__ = AsyncMock(return_value=False)
        session.get.return_value = _AsyncContextManagerMock(mock_response)
        return session

    async def test_get_index_price_returns_data(
        self, client: DeribitClient, mock_session: MagicMock, mock_response: MagicMock
    ) -> None:
        mock_response.json.return_value = {
            "result": {"currency": "BTC", "index_price": 60000.50}
        }

        with patch("aiohttp.ClientSession", return_value=mock_session):
            result = await client.get_index_price("btc_usd")

        assert isinstance(result, DeribitIndexPrice)
        assert result.ticker == "btc_usd"
        assert result.price == 60000.50
        mock_session.get.assert_called_once_with(
            "https://www.deribit.com/api/v2/public/get_index_price",
            params={"index_name": "btc_usd"},
        )
        mock_response.raise_for_status.assert_called_once_with()
        mock_response.json.assert_awaited_once_with()

    async def test_get_index_price_retries_on_error(
        self, client: DeribitClient, mock_session: MagicMock
    ) -> None:
        mock_session.get.side_effect = aiohttp.ClientError("Connection error")

        with (
            patch("aiohttp.ClientSession", return_value=mock_session),
            patch("app.modules.deribit.client.asyncio.sleep", new_callable=AsyncMock) as sleep,
        ):
            with pytest.raises(DeribitApiError) as exc_info:
                await client.get_index_price("btc_usd")

        assert exc_info.value.ticker == "btc_usd"
        assert "failed after 3 attempts" in exc_info.value.message
        assert mock_session.get.call_count == 3
        assert [call.args for call in sleep.await_args_list] == [(0.1,), (0.2,)]

    async def test_get_index_price_retries_then_returns_data(
        self, client: DeribitClient, mock_session: MagicMock, mock_response: MagicMock
    ) -> None:
        mock_response.json.return_value = {"result": {"index_price": "60000.50"}}
        mock_session.get.side_effect = [
            aiohttp.ClientError("Temporary connection error"),
            _AsyncContextManagerMock(mock_response),
        ]

        with (
            patch("aiohttp.ClientSession", return_value=mock_session),
            patch("app.modules.deribit.client.asyncio.sleep", new_callable=AsyncMock) as sleep,
        ):
            result = await client.get_index_price("btc_usd")

        assert result == DeribitIndexPrice(ticker="btc_usd", price=60000.50)
        assert mock_session.get.call_count == 2
        sleep.assert_awaited_once_with(0.1)

    @pytest.mark.parametrize(
        "payload",
        [
            {},
            {"result": {}},
            {"result": {"index_price": "not-a-number"}},
        ],
    )
    async def test_get_index_price_raises_on_invalid_response(
        self,
        client: DeribitClient,
        mock_session: MagicMock,
        mock_response: MagicMock,
        payload: dict[str, object],
    ) -> None:
        mock_response.json.return_value = payload

        with (
            patch("aiohttp.ClientSession", return_value=mock_session),
            patch("app.modules.deribit.client.asyncio.sleep", new_callable=AsyncMock),
        ):
            with pytest.raises(DeribitApiError) as exc_info:
                await client.get_index_price("btc_usd")

        assert exc_info.value.ticker == "btc_usd"
        assert mock_session.get.call_count == 3
