from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class MarketDataResponse(BaseModel):
    symbol: str
    name: Optional[str]
    category: str
    current_price: Optional[float]
    open_price: Optional[float]
    high_price: Optional[float]
    low_price: Optional[float]
    close_price: Optional[float]
    previous_close: Optional[float]
    daily_change: Optional[float]
    daily_change_percent: Optional[float]
    weekly_change: Optional[float]
    monthly_change: Optional[float]
    volume: Optional[float]
    market_cap: Optional[float]
    bid: Optional[float]
    ask: Optional[float]
    spread: Optional[float]
    atr_14: Optional[float]
    volatility: Optional[float]
    extra_data: Optional[dict]
    timestamp: Optional[datetime]

    class Config:
        from_attributes = True
