from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Price:
    ticker: str
    price: float
    timestamp: int
    created_at: Optional[datetime] = None
