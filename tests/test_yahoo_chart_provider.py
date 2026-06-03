from app.providers.yahoo_chart_provider import parse_history, parse_quote


def test_parse_quote_uses_regular_market_price_and_previous_close():
    payload = {
        "chart": {
            "result": [
                {
                    "meta": {
                        "symbol": "AAPL",
                        "regularMarketPrice": 312.06,
                        "chartPreviousClose": 304.99,
                        "longName": "Apple Inc.",
                    }
                }
            ],
            "error": None,
        }
    }

    quote = parse_quote(payload, "AAPL")

    assert quote is not None
    assert quote.ticker == "AAPL"
    assert quote.name == "Apple Inc."
    assert quote.price == 312.06
    assert quote.previous_close == 304.99


def test_parse_history_maps_timestamps_and_skips_missing_closes():
    payload = {
        "chart": {
            "result": [
                {
                    "timestamp": [1780084800, 1780171200],
                    "indicators": {"quote": [{"close": [312.06, None]}]},
                }
            ],
            "error": None,
        }
    }

    points = parse_history(payload, "AAPL")

    assert len(points) == 1
    assert points[0].close == 312.06
