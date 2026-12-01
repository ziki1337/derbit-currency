class PriceNotFoundError(Exception):
    def __init__(self, ticker: str):
        self.ticker = ticker
        super().__init__(f"Price data for ticker '{ticker}' not found")


class PriceDateNotFoundError(Exception):
    def __init__(self, ticker: str, filter_date: str):
        self.ticker = ticker
        self.filter_date = filter_date
        super().__init__(f"Price data for ticker '{ticker}' on date '{filter_date}' not found")
