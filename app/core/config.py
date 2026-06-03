from dataclasses import dataclass
from functools import lru_cache
from os import getenv


@dataclass(frozen=True)
class Settings:
    app_name: str = "Python Stock Monitor"
    log_level: str = "INFO"
    top_stocks_cache_ttl_seconds: int = 60
    history_cache_ttl_seconds: int = 900
    yahoo_chart_base_url: str = "https://query1.finance.yahoo.com"
    provider_timeout_seconds: float = 5.0
    provider_user_agent: str = "Mozilla/5.0"


def _int_setting(name: str, default: int) -> int:
    value = getenv(name)
    if value is None:
        return default
    try:
        return int(value)
    except ValueError:
        return default


def _float_setting(name: str, default: float) -> float:
    value = getenv(name)
    if value is None:
        return default
    try:
        return float(value)
    except ValueError:
        return default


@lru_cache
def get_settings() -> Settings:
    return Settings(
        app_name=getenv("STOCK_MONITOR_APP_NAME", Settings.app_name),
        log_level=getenv("STOCK_MONITOR_LOG_LEVEL", Settings.log_level),
        top_stocks_cache_ttl_seconds=_int_setting(
            "STOCK_MONITOR_TOP_CACHE_TTL_SECONDS",
            Settings.top_stocks_cache_ttl_seconds,
        ),
        history_cache_ttl_seconds=_int_setting(
            "STOCK_MONITOR_HISTORY_CACHE_TTL_SECONDS",
            Settings.history_cache_ttl_seconds,
        ),
        yahoo_chart_base_url=getenv(
            "STOCK_MONITOR_YAHOO_CHART_BASE_URL",
            Settings.yahoo_chart_base_url,
        ),
        provider_timeout_seconds=_float_setting(
            "STOCK_MONITOR_PROVIDER_TIMEOUT_SECONDS",
            Settings.provider_timeout_seconds,
        ),
        provider_user_agent=getenv(
            "STOCK_MONITOR_PROVIDER_USER_AGENT",
            Settings.provider_user_agent,
        ),
    )
