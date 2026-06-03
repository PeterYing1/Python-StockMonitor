# Python Stock Monitor

Python Stock Monitor is a FastAPI web application that displays the top 10 daily gainers from the Dow Jones Industrial Average and renders historical closing-price trends for a selected stock.

The dashboard supports these chart durations:

- Quarter
- 1 year
- 3 years
- 5 years

The app uses the Yahoo Finance chart endpoint for no-key market data, keeps that dependency behind a provider layer, and includes tests that mock external market-data calls.

## Features

- Ranks Dow Jones Industrial Average constituents by daily percentage gain.
- Displays the top 10 ranked stocks in a responsive dashboard.
- Shows historical closing-price trend charts with Chart.js.
- Provides JSON APIs for health, top stocks, and stock history.
- Uses a layered architecture: API routes, services, providers, core utilities, web assets, and tests.
- Includes in-memory TTL caching to reduce repeated provider calls.
- Uses no-key Yahoo Finance chart data to rank Dow Jones gainers.

## Project Structure

```text
app/
  api/          FastAPI routes and dependencies
  core/         settings, logging, cache, and errors
  models/       response and domain models
  providers/    market data provider interface and Yahoo chart implementation
  services/     business logic for ranking and history retrieval
  web/          dashboard template and static assets
tests/          pytest test suite
```

## Setup

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If you are not using PowerShell, activate the virtual environment using the equivalent command for your shell.

## Run

From Command Prompt, you can use the project launcher:

```bat
run-server.cmd
```

The launcher uses the known local Python install, creates `.venv` if needed, installs missing dependencies, and starts the app at `http://127.0.0.1:9092`.

Or run Uvicorn directly from an activated environment:

```powershell
python -m uvicorn app.main:app --reload
```

Open the dashboard:

```text
http://127.0.0.1:9092
```

Health check:

```text
http://127.0.0.1:9092/api/health
```

## API Endpoints

```text
GET /api/health
GET /api/stocks/top?limit=10
GET /api/stocks/{ticker}/history?duration=quarter
```

Supported history durations:

- `quarter`
- `1y`
- `3y`
- `5y`

## Test

```powershell
python -m pytest
```

The test suite mocks market-data calls, so tests do not require live Yahoo Finance availability.

## Configuration

The app runs locally without an API key. Optional environment variables:

```text
STOCK_MONITOR_APP_NAME
STOCK_MONITOR_LOG_LEVEL
STOCK_MONITOR_TOP_CACHE_TTL_SECONDS
STOCK_MONITOR_HISTORY_CACHE_TTL_SECONDS
STOCK_MONITOR_YAHOO_CHART_BASE_URL
STOCK_MONITOR_PROVIDER_TIMEOUT_SECONDS
STOCK_MONITOR_PROVIDER_USER_AGENT
```

Example:

```powershell
$env:STOCK_MONITOR_LOG_LEVEL = "DEBUG"
python -m uvicorn app.main:app --reload
```

## Troubleshooting

If the dashboard loads but stock data does not appear, check the API response from:

```text
http://127.0.0.1:9092/api/stocks/top?limit=10
```

The running application depends on Yahoo Finance chart responses. Temporary network, rate-limit, or provider-response issues can cause the app to show its provider-error state even when the local application is healthy.
