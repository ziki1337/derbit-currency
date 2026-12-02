from dataclasses import dataclass

@dataclass
class DeribitIndexPrice:
    ticker: str
    price: float
