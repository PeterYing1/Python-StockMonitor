from fastapi import Request

from app.services.stock_service import StockService


def get_stock_service(request: Request) -> StockService:
    return request.app.state.stock_service
