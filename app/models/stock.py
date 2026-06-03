from datetime import date, datetime

from pydantic import BaseModel, ConfigDict


class HealthResponse(BaseModel):
    status: str


class StockQuote(BaseModel):
    ticker: str
    name: str
    price: float
    previous_close: float

    @property
    def change(self) -> float:
        return self.price - self.previous_close

    @property
    def change_percent(self) -> float:
        if self.previous_close == 0:
            return 0.0
        return (self.change / self.previous_close) * 100


class StockSummary(BaseModel):
    ticker: str
    name: str
    price: float
    change: float
    change_percent: float

    model_config = ConfigDict(json_schema_extra={"description": "Ranked stock summary"})


class TopStocksResponse(BaseModel):
    items: list[StockSummary]
    as_of: datetime


class HistoryPoint(BaseModel):
    date: date
    close: float


class HistoryResponse(BaseModel):
    ticker: str
    duration: str
    points: list[HistoryPoint]
