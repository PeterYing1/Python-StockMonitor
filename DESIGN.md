# Python Stock Monitor Design

## Summary

Python Stock Monitor is a FastAPI web application that retrieves the top 10 daily gainers from the Dow Jones Industrial Average constituents and displays them on a webpage with an interactive historical price trend chart.

The dashboard supports selectable historical durations:

- Quarter
- 1 year
- 3 years
- 5 years

This document is the implementation source of truth for the project. Application code, tests, and documentation should remain aligned with this design.

## Goals

- Display the top 10 Dow Jones Industrial Average stocks ranked by current-day percentage gain.
- Show a historical closing-price trend for a selected stock.
- Let users switch the chart duration between quarter, 1 year, 3 years, and 5 years.
- Use a Python-first enterprise-style architecture with clear layers, testable services, typed code, structured logging, validation, and graceful error handling.
- Keep the first version simple enough to run locally while leaving room to replace the market data provider later.

## Non-Goals

- No authentication or user accounts in the first version.
- No trading, portfolio management, alerts, or recommendations.
- No paid market data integration in the first version.
- No database requirement for the first version unless a future design revision adds persistence.

## Technology Choices

- Python for the application language.
- FastAPI for the web framework and JSON APIs.
- Server-rendered HTML for the initial dashboard shell.
- Lightweight browser JavaScript for dashboard interactions.
- Chart.js for the historical trend chart.
- Yahoo Finance chart endpoint for no-key quote and historical market data.
- pytest for automated tests.
- In-memory TTL caching to reduce repeated market-data requests.

## Definition of Top 10 Dow Jones Stocks

"Top 10 Dow Jones stocks" means the 10 current Dow Jones Industrial Average constituents with the highest current-day percentage gain.

The daily percentage gain should be calculated from market data returned by the provider. The ranking should ignore symbols that do not have enough valid quote data for the calculation and should handle provider failures gracefully.

## Data Provider Strategy

The implementation uses the Yahoo Finance chart endpoint directly. Market data access must be isolated behind a provider interface so the rest of the application does not depend directly on Yahoo response shapes.

The provider should support:

- Retrieving daily time-series data for the Dow Jones Industrial Average constituent tickers and deriving current quote data from the latest two closes.
- Retrieving historical price data for a ticker and supported duration.
- Returning normalized application models rather than raw provider responses.

The first version should use a checked-in fallback list of Dow Jones Industrial Average tickers. Live constituent scraping can be added later, but should not be required for local operation.

The Yahoo chart endpoint does not require an API key. The provider fetches chart data for each ticker, derives current quote data from `regularMarketPrice` and `chartPreviousClose`, and treats provider failures as stable market-data errors.

## Application Architecture

Use a layered structure:

- `app/main.py`: FastAPI application factory or entrypoint.
- `app/api`: API route definitions.
- `app/services`: business logic such as ranking, duration mapping, and history retrieval.
- `app/providers`: market data provider interface and Yahoo chart implementation.
- `app/core`: settings, logging, cache, and shared errors.
- `app/models`: typed request and response models where useful.
- `app/web`: dashboard templates and static assets.
- `tests`: unit, API, and smoke tests.

Dependencies should flow inward:

- API routes call services.
- Services call provider interfaces and cache utilities.
- Providers encapsulate external data-source details.
- UI JavaScript calls documented API endpoints.

## API Contract

### `GET /api/health`

Returns basic service status.

Expected response:

```json
{
  "status": "ok"
}
```

### `GET /api/stocks/top?limit=10`

Returns the top Dow Jones Industrial Average daily gainers.

Behavior:

- `limit` defaults to `10`.
- `limit` should be validated to prevent unreasonable values.
- Results should be sorted by daily percentage gain descending.

Response shape:

```json
{
  "items": [
    {
      "ticker": "AAPL",
      "name": "Apple Inc.",
      "price": 123.45,
      "change": 1.23,
      "change_percent": 1.01
    }
  ],
  "as_of": "2026-05-31T12:00:00Z"
}
```

### `GET /api/stocks/{ticker}/history?duration=quarter`

Returns historical closing-price data for a supported duration.

Supported `duration` values:

- `quarter`
- `1y`
- `3y`
- `5y`

Response shape:

```json
{
  "ticker": "AAPL",
  "duration": "1y",
  "points": [
    {
      "date": "2026-05-31",
      "close": 123.45
    }
  ]
}
```

Invalid tickers or unsupported durations should return a clear client error. Provider failures should return a stable error response without exposing raw provider internals.

## Web Dashboard Behavior

The root page `/` serves the dashboard.

The dashboard should:

- Load the top 10 gainers on startup.
- Display ticker, company name, current price, absolute change, and percentage change.
- Select the first stock by default when data is available.
- Fetch and render historical chart data for the selected stock.
- Let users switch between quarter, 1 year, 3 years, and 5 years.
- Show loading, empty, and error states.
- Be responsive on desktop and mobile.

The chart should display closing prices over time. The page should avoid financial advice language and should present the data as informational market data only.

## Configuration

Use typed settings loaded from environment variables where appropriate.

Initial settings may include:

- application name
- log level
- cache TTL for top stock data
- cache TTL for historical data
- Yahoo chart base URL, provider timeout, and provider user agent

Defaults should allow the app to run locally without extra configuration.

## Logging and Error Handling

Use structured, consistent logging for:

- application startup
- provider calls and failures
- API errors
- unexpected exceptions

Errors returned to clients should be clear and stable. Avoid leaking stack traces or raw third-party provider errors through the API.

## Caching

Use in-memory TTL caching in the first version.

Cache separately:

- top stock ranking data
- historical data per ticker and duration

The cache should reduce repeated calls during normal dashboard use while keeping data reasonably fresh for an internal demo.

## Testing Strategy

Use pytest.

Required coverage:

- ranking logic with mocked quote data
- duration validation and provider period mapping
- provider error handling
- API health endpoint
- top stocks API response behavior
- historical data API response behavior
- invalid ticker and invalid duration handling
- dashboard HTML smoke test

External market data calls should be mocked in automated tests. Tests should not depend on live market availability.

## Delivery Expectations

The implementation should include:

- application source code
- tests
- dependency file
- README with setup, run, and test instructions
- `.gitignore`

Before delivery, run the automated test suite. If a local server is started for review, provide the local URL.

## Assumptions

- The Yahoo chart endpoint is acceptable for the first version because this project is intended as a local/internal application or prototype.
- No authentication is required.
- The first implementation uses a checked-in fallback Dow Jones Industrial Average ticker list.
- Documentation-first setup is required for this and future new projects: create or update `DESIGN.md` and `AGENTS.md` before implementation work begins.
