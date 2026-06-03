from typing import Protocol

from app.models.stock import HistoryPoint, StockQuote


class MarketDataProvider(Protocol):
    def get_quotes(self, tickers: list[str]) -> list[StockQuote]:
        """Return normalized quote data for tickers."""

    def get_history(self, ticker: str, period: str) -> list[HistoryPoint]:
        """Return normalized historical closing prices for ticker and provider period."""
