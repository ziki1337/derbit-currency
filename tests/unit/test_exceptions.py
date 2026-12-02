from app.core.domain_exceptions import PriceNotFoundError, PriceDateNotFoundError, DeribitApiError


class TestPriceNotFoundError:
    def test_default_message(self) -> None:
        exc = PriceNotFoundError("btc_usd")
        assert exc.ticker == "btc_usd"
        assert str(exc) == "Price data for ticker 'btc_usd' not found"


class TestPriceDateNotFoundError:
    def test_default_message(self) -> None:
        exc = PriceDateNotFoundError("btc_usd", "2026-12-01")
        assert exc.ticker == "btc_usd"
        assert exc.filter_date == "2026-12-01"
        assert str(exc) == "Price data for ticker 'btc_usd' on date '2026-12-01' not found"


class TestDeribitApiError:
    def test_default_message(self) -> None:
        exc = DeribitApiError("btc_usd", "timeout")
        assert exc.ticker == "btc_usd"
        assert exc.message == "timeout"
        assert str(exc) == "Deribit API error for ticker 'btc_usd': timeout"
