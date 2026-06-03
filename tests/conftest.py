from datetime import date

import pytest

from app.core.config import Settings
from app.models.stock import HistoryPoint, StockQuote
from app.services.stock_service import StockService


class FakeProvider:
    def __init__(self) -> None:
        self.history_periods: list[str] = []

    def get_quotes(self, tickers: list[str]) -> list[StockQuote]:
        return [
            StockQuote(ticker="AAA", name="Alpha", price=110, previous_close=100),
            StockQuote(ticker="BBB", name="Beta", price=101, previous_close=100),
            StockQuote(ticker="CCC", name="Gamma", price=95, previous_close=100),
        ]

    def get_history(self, ticker: str, period: str) -> list[HistoryPoint]:
        self.history_periods.append(period)
        return [
            HistoryPoint(date=date(2026, 1, 1), close=100),
            HistoryPoint(date=date(2026, 1, 2), close=102),
        ]


@pytest.fixture
def fake_provider() -> FakeProvider:
    return FakeProvider()


@pytest.fixture
def stock_service(fake_provider: FakeProvider) -> StockService:
    return StockService(
        provider=fake_provider,
        settings=Settings(top_stocks_cache_ttl_seconds=1, history_cache_ttl_seconds=1),
        tickers=("AAA", "BBB", "CCC"),
    )
