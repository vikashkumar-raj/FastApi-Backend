from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
# Sahi functions import ho rahe hain
from app.services.analyzer import get_gemini_response, analyze_prediction

router = APIRouter(prefix="/api", tags=["Dashboard"])

# --- Models ---
class ChatRequest(BaseModel):
    message: str
    user_context: dict

# --- Endpoints ---

@router.post("/chat")
async def chat_with_ai(req: ChatRequest):
    """
    User ke messages ka Gemini se short response mangta hai. [cite: 2025-10-21]
    """
    try:
        # FIX: Yahan get_gemini_response use hoga
        response = get_gemini_response(req.message, req.user_context)
        return {"response": response}
    except Exception as e:
        print(f"Chat Error: {str(e)}")
        raise HTTPException(status_code=500, detail="AI Assistant Error")

@router.get("/market-news")
async def get_news():
    """
    Frontend Dashboard ke liye initial news data.
    """
    return [
        {"id": 1, "title": "Fed Signals Rate Cut", "sentiment": "positive", "impact": "High"},
        {"id": 2, "title": "Tech Earnings Beat", "sentiment": "positive", "impact": "Medium"}
    ]

@router.post("/prediction-analysis")
async def analyze_trade_prediction(ticker: str, target_price: float, price_direction: str):
    """
    Trade signal IQ aur AI view analyze karta hai.
    """
    try:
        # Sahi function call analyzer.py se
        return analyze_prediction(ticker, target_price, price_direction)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Trade analysis failed.")