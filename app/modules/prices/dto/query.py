from datetime import date
from pydantic import BaseModel, Field


class TickerQuery(BaseModel):
    ticker: str = Field(
        ...,
        description="Тикер валюты, например btc_usd или eth_usd",
        pattern=r'^[a-zA-Z_]+$',
        min_length=1,
        max_length=20,
    )


class PriceDateFilterQuery(TickerQuery):
    filter_date: date = Field(
        ...,
        description="Дата в формате YYYY-MM-DD",
    )
