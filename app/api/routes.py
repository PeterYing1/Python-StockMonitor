from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import HTMLResponse

from app.api.dependencies import get_stock_service
from app.core.errors import InvalidTickerError, MarketDataError, UnsupportedDurationError
from app.models.stock import HealthResponse, HistoryResponse, TopStocksResponse
from app.services.stock_service import StockService

router = APIRouter()
WEB_ROOT = Path(__file__).resolve().parents[1] / "web"


@router.get("/", response_class=HTMLResponse, include_in_schema=False)
def dashboard() -> HTMLResponse:
    return HTMLResponse((WEB_ROOT / "templates" / "index.html").read_text(encoding="utf-8"))


@router.get("/api/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@router.get("/api/stocks/top", response_model=TopStocksResponse)
def top_stocks(
    limit: int = Query(default=10, ge=1, le=30),
    service: StockService = Depends(get_stock_service),
) -> TopStocksResponse:
    try:
        return service.get_top_gainers(limit=limit)
    except MarketDataError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.get("/api/stocks/{ticker}/history", response_model=HistoryResponse)
def stock_history(
    ticker: str,
    duration: str = Query(default="quarter"),
    service: StockService = Depends(get_stock_service),
) -> HistoryResponse:
    try:
        return service.get_history(ticker=ticker, duration=duration)
    except (InvalidTickerError, UnsupportedDurationError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except MarketDataError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
