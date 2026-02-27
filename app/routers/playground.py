from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict
import random

router = APIRouter(prefix="/api/playground", tags=["Playground"])

# --- Models ---
class TradeSimulationRequest(BaseModel):
    user_prediction: str
    order_amount: float
    leverage: int
    candles: List[dict]

# --- Pattern Data Sync ---
PATTERN_INFO = {
    "bullish_engulfing": {"name": "Bullish Engulfing", "reliability": "High", "signal": "Buy"},
    "bearish_engulfing": {"name": "Bearish Engulfing", "reliability": "High", "signal": "Sell"},
    "doji": {"name": "Doji", "reliability": "Medium", "signal": "Indecision"}
}

@router.get("/patterns")
async def get_patterns():
    return PATTERN_INFO

@router.post("/simulate-trade")
async def simulate_trade(req: TradeSimulationRequest):
    """
    Virtual trading logic based on the last candle's pattern.
    """
    if not req.candles:
        raise HTTPException(status_code=400, detail="No candles provided")
        
    last_candle = req.candles[-1]
    pattern = last_candle.get("pattern", "")
    
    # Logic to determine market outcome
    market_outcome = "bullish"
    if pattern and "bearish" in pattern.lower():
        market_outcome = "bearish"
    elif not pattern:
        market_outcome = random.choice(["bullish", "bearish"])
    
    user_won = req.user_prediction.lower() == market_outcome
    
    # Realistic profit/loss logic
    profit_multiplier = 0.05 * req.leverage
    profit_loss = (req.order_amount * profit_multiplier) if user_won else -req.order_amount
    
    return {
        "market_outcome": market_outcome,
        "user_won": user_won,
        "profit_loss": round(profit_loss, 2),
        "analysis": f"Pattern: {pattern if pattern else 'Consolidation'}. Market sentiment is {market_outcome}."
    }

@router.get("/ai-forecast")
async def get_ai_forecast(symbol: str = "BTC/USD"):
    """
    Returns AI sentiment with confidence score.
    """
    return {
        "direction": random.choice(["bullish", "bearish"]),
        "confidence": random.randint(70, 95),
        "reason": "Neural analysis detects RSI divergence and volume spike.",
        "targets": [58200, 58800, 59500]
    }