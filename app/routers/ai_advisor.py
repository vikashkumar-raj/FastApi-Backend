from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from app.services.analyzer import get_gemini_response, analyze_prediction

router = APIRouter(prefix="/ai-advisor", tags=["AI Advisor"])

# --- Request/Response Models ---

class ChatRequest(BaseModel):
    text: str
    user_context: dict

class ChatResponse(BaseModel):
    text: str
    type: str
    time: str = "Just now"
    action: Optional[str] = None

class PredictionRequest(BaseModel):
    ticker: str
    target_price: float
    price_direction: str

# --- API Endpoints ---

@router.post("/chat", response_model=ChatResponse)
async def chat_with_ai(request: ChatRequest):
    """
    User messages ka Gemini se short response generate karta hai.
    """
    try:
        input_text = request.text.lower()
        
        # 1. Static Portfolio Check (Fast response for specific terms)
        if "portfolio" in input_text or "performance" in input_text:
            p_val = request.user_context.get('portfolioValue', '5,74,220')
            sector = request.user_context.get('topSector', 'Tech')
            return ChatResponse(
                text=f"📊 Portfolio: ₹{p_val}. {sector} sector is driving your gains.",
                type="analysis",
                action="View Breakdown"
            )

        # 2. Gemini API call (For everything else)
        response_text = get_gemini_response(request.text, request.user_context)
        
        # Determining message type based on AI response content
        msg_type = "conversational"
        if "risk" in response_text.lower():
            msg_type = "warning"
        elif "learn" in response_text.lower() or "lesson" in response_text.lower():
            msg_type = "learning"
        
        return ChatResponse(
            text=response_text,
            type=msg_type
        )
        
    except Exception as e:
        # Error logging for production
        print(f"Chat error: {str(e)}")
        raise HTTPException(status_code=500, detail="AI Assistant currently unavailable.")

@router.post("/analyze-trade")
async def analyze_trade(request: PredictionRequest):
    """
    Trade signals analyze karta hai prediction logic use karke.
    """
    try:
        analysis = analyze_prediction(
            request.ticker, 
            request.target_price, 
            request.price_direction
        )
        return analysis
    except Exception as e:
        print(f"Analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail="Trade analysis failed.")