from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class PriceItem(BaseModel):
    ticker: str
    price: float
    timestamp: int
    created_at: Optional[datetime] = None


class PriceListResponse(BaseModel):
    items: List[PriceItem]


class PriceLastResponse(BaseModel):
    item: Optional[PriceItem] = None
