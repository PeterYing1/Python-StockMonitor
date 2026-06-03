import logging
from datetime import date
from typing import Any

import httpx

from app.core.config import Settings
from app.core.errors import MarketDataError
from app.models.stock import HistoryPoint, StockQuote
from app.providers.djia import DJIA_NAMES

logger = logging.getLogger(__name__)

PERIOD_RANGES: dict[str, str] = {
    "3mo": "3mo",
    "1y": "1y",
    "3y": "3y",
    "5y": "5y",
}


class YahooChartMarketDataProvider:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def get_quotes(self, tickers: list[str]) -> list[StockQuote]:
        quotes: list[StockQuote] = []
        for ticker in tickers:
            payload = self._fetch_chart(ticker, range_value="5d")
            quote = parse_quote(payload, ticker)
            if quote is not None:
                quotes.append(quote)
        return quotes

    def get_history(self, ticker: str, period: str) -> list[HistoryPoint]:
        payload = self._fetch_chart(ticker, range_value=PERIOD_RANGES.get(period, "3mo"))
        return parse_history(payload, ticker)

    def _fetch_chart(self, ticker: str, range_value: str) -> dict[str, Any]:
        try:
            with httpx.Client(
                base_url=self._settings.yahoo_chart_base_url,
                timeout=self._settings.provider_timeout_seconds,
                follow_redirects=True,
                headers={"User-Agent": self._settings.provider_user_agent},
            ) as client:
                response = client.get(
                    f"/v8/finance/chart/{ticker}",
                    params={"range": range_value, "interval": "1d"},
                )
                response.raise_for_status()
                return response.json()
        except httpx.TimeoutException as exc:
            logger.warning("Yahoo Finance chart request timed out", extra={"ticker": ticker})
            raise MarketDataError("Yahoo Finance request timed out.") from exc
        except (httpx.HTTPError, ValueError) as exc:
            logger.warning("Yahoo Finance chart request failed", extra={"ticker": ticker})
            raise MarketDataError("Yahoo Finance request failed.") from exc


def parse_quote(payload: dict[str, Any], ticker: str) -> StockQuote | None:
    result = _chart_result(payload, ticker)
    meta = result.get("meta")
    if not isinstance(meta, dict):
        raise MarketDataError(f"Yahoo Finance response did not include metadata for {ticker}.")

    price = _number(meta.get("regularMarketPrice"))
    previous_close = _number(meta.get("chartPreviousClose"))
    if price is None or previous_close is None or previous_close <= 0:
        return None

    name = meta.get("longName") or meta.get("shortName") or DJIA_NAMES.get(ticker, ticker)
    return StockQuote(
        ticker=ticker,
        name=str(name),
        price=price,
        previous_close=previous_close,
    )


def parse_history(payload: dict[str, Any], ticker: str) -> list[HistoryPoint]:
    result = _chart_result(payload, ticker)
    timestamps = result.get("timestamp")
    quotes = result.get("indicators", {}).get("quote", [])
    if not isinstance(timestamps, list) or not quotes or not isinstance(quotes[0], dict):
        raise MarketDataError(f"Yahoo Finance response did not include history for {ticker}.")

    closes = quotes[0].get("close")
    if not isinstance(closes, list):
        raise MarketDataError(f"Yahoo Finance response did not include close prices for {ticker}.")

    points: list[HistoryPoint] = []
    for timestamp, close in zip(timestamps, closes, strict=False):
        numeric_close = _number(close)
        if numeric_close is None:
            continue
        points.append(
            HistoryPoint(
                date=date.fromtimestamp(int(timestamp)),
                close=numeric_close,
            )
        )

    if not points:
        raise MarketDataError(f"No Yahoo Finance history is available for {ticker}.")
    return points


def _chart_result(payload: dict[str, Any], ticker: str) -> dict[str, Any]:
    chart = payload.get("chart")
    if not isinstance(chart, dict):
        raise MarketDataError("Yahoo Finance response could not be parsed.")

    error = chart.get("error")
    if error:
        description = error.get("description") if isinstance(error, dict) else None
        raise MarketDataError(description or f"Yahoo Finance returned an error for {ticker}.")

    results = chart.get("result")
    if not isinstance(results, list) or not results or not isinstance(results[0], dict):
        raise MarketDataError(f"Yahoo Finance response did not include chart data for {ticker}.")
    return results[0]


def _number(value: Any) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None
