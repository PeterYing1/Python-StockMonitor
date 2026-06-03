from datetime import UTC, datetime

from app.core.cache import TTLCache
from app.core.config import Settings
from app.core.errors import InvalidTickerError, MarketDataError, UnsupportedDurationError
from app.models.stock import HistoryResponse, StockSummary, TopStocksResponse
from app.providers.base import MarketDataProvider
from app.providers.djia import DJIA_TICKERS

SUPPORTED_DURATIONS: dict[str, str] = {
    "quarter": "3mo",
    "1y": "1y",
    "3y": "3y",
    "5y": "5y",
}


class StockService:
    def __init__(
        self,
        provider: MarketDataProvider,
        settings: Settings,
        tickers: tuple[str, ...] = DJIA_TICKERS,
    ) -> None:
        self._provider = provider
        self._settings = settings
        self._tickers = tuple(t.upper() for t in tickers)
        self._top_cache: TTLCache[TopStocksResponse] = TTLCache()
        self._history_cache: TTLCache[HistoryResponse] = TTLCache()

    def get_top_gainers(self, limit: int = 10) -> TopStocksResponse:
        cache_key = f"top:{limit}"
        cached = self._top_cache.get(cache_key)
        if cached is not None:
            return cached

        quotes = self._provider.get_quotes(list(self._tickers))
        summaries = [
            StockSummary(
                ticker=quote.ticker,
                name=quote.name,
                price=round(quote.price, 2),
                change=round(quote.change, 2),
                change_percent=round(quote.change_percent, 2),
            )
            for quote in quotes
            if quote.previous_close > 0
        ]
        summaries.sort(key=lambda item: item.change_percent, reverse=True)

        if not summaries:
            raise MarketDataError("No valid quote data is currently available.")

        response = TopStocksResponse(
            items=summaries[:limit],
            as_of=datetime.now(tz=UTC),
        )
        self._top_cache.set(
            cache_key,
            response,
            self._settings.top_stocks_cache_ttl_seconds,
        )
        return response

    def get_history(self, ticker: str, duration: str) -> HistoryResponse:
        normalized_ticker = ticker.upper()
        if normalized_ticker not in self._tickers:
            raise InvalidTickerError(f"{ticker} is not a supported Dow Jones ticker.")

        provider_period = SUPPORTED_DURATIONS.get(duration)
        if provider_period is None:
            raise UnsupportedDurationError(
                "Duration must be one of: quarter, 1y, 3y, 5y."
            )

        cache_key = f"history:{normalized_ticker}:{duration}"
        cached = self._history_cache.get(cache_key)
        if cached is not None:
            return cached

        points = self._provider.get_history(normalized_ticker, provider_period)
        if not points:
            raise MarketDataError(f"No historical data is available for {normalized_ticker}.")

        response = HistoryResponse(
            ticker=normalized_ticker,
            duration=duration,
            points=points,
        )
        self._history_cache.set(
            cache_key,
            response,
            self._settings.history_cache_ttl_seconds,
        )
        return response
