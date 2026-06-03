from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.providers.yahoo_chart_provider import YahooChartMarketDataProvider
from app.services.stock_service import StockService


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)

    application = FastAPI(title=settings.app_name)
    application.state.stock_service = StockService(YahooChartMarketDataProvider(settings), settings)
    application.mount("/static", StaticFiles(directory="app/web/static"), name="static")
    application.include_router(router)
    return application


app = create_app()
