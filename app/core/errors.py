class StockMonitorError(Exception):
    """Base application exception."""


class MarketDataError(StockMonitorError):
    """Raised when market data cannot be retrieved or normalized."""


class InvalidTickerError(StockMonitorError):
    """Raised when a ticker is not part of the supported DJIA universe."""


class UnsupportedDurationError(StockMonitorError):
    """Raised when a chart duration is not supported."""
