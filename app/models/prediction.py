from pydantic import BaseModel

class StockPrediction(BaseModel):
    ticker: str
    target_price: float
    horizon_days: int
    price_direction: str  # "Bullish" or "Bearish"
    reason: str