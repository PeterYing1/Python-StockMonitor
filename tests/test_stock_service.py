import pytest

from app.core.errors import InvalidTickerError, UnsupportedDurationError


def test_get_top_gainers_sorts_by_daily_percent_change(stock_service):
    response = stock_service.get_top_gainers(limit=2)

    assert [item.ticker for item in response.items] == ["AAA", "BBB"]
    assert response.items[0].change == 10
    assert response.items[0].change_percent == 10


def test_get_history_maps_supported_duration(stock_service, fake_provider):
    response = stock_service.get_history("aaa", "quarter")

    assert response.ticker == "AAA"
    assert response.duration == "quarter"
    assert fake_provider.history_periods == ["3mo"]


def test_get_history_rejects_unsupported_duration(stock_service):
    with pytest.raises(UnsupportedDurationError):
        stock_service.get_history("AAA", "2y")


def test_get_history_rejects_unknown_ticker(stock_service):
    with pytest.raises(InvalidTickerError):
        stock_service.get_history("ZZZ", "1y")
