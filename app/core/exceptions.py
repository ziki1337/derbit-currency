from fastapi import HTTPException


class PriceNotFoundError(HTTPException):
    """Цена по указанному тикеру не найдена в базе данных."""

    def __init__(self, ticker: str):
        super().__init__(
            status_code=404,
            detail=f"Price data for ticker '{ticker}' not found",
        )


class PriceDateNotFoundError(HTTPException):
    """Цены по указанному тикеру и дате не найдены."""

    def __init__(self, ticker: str, filter_date: str):
        super().__init__(
            status_code=404,
            detail=f"Price data for ticker '{ticker}' on date '{filter_date}' not found",
        )
