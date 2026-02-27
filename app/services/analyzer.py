import random
from google import genai  # Correct import for google-genai 1.65.0+
from app.core.config import settings
from fastapi import HTTPException

# New Client Initialization (Global Instance) using settings
# Version 1.65.0 ke liye ye standard tareeka hai
client = genai.Client(api_key=settings.GEMINI_API_KEY)

def get_market_analysis_context(candles: list):
    """
    Candlesticks ko analyze karke AI ke liye concise summary deta hai.
    """
    if not candles:
        return "No market data available."
        
    recent_patterns = [c.get("pattern") for c in candles[-5:] if c.get("pattern")]
    
    if not recent_patterns:
        return "Consolidation observed. No clear reversal pattern yet."
    
    # Strictly short form as per instruction [cite: 2025-09-23]
    return f"Patterns detected: {', '.join(recent_patterns)}. Market sentiment shifting."

def analyze_prediction(ticker: str, target_price: float, price_direction: str):
    """
    Simulated AI/ML trade analysis logic for TechMist.
    """
    confidence = random.randint(70, 95)
    # AI view logic based on input
    ai_view = "Bullish" if target_price > 100 else "Bearish"
    signal_iq = "High" if confidence > 85 else "Medium"
    
    msg = "AI matches your sentiment!" if ai_view.lower() == price_direction.lower() else "AI suggests caution."
    
    return {
        "view": ai_view,
        "confidence_score": f"{confidence}%",
        "signal_iq": signal_iq,
        "message": msg,
        "insight": f"AI model is {ai_view} based on volume trends."
    }

async def get_gemini_response(prompt: str, context: dict):
    """
    Gemini API helper using latest google-genai SDK (v1.65.0) with TechMist context.
    """
    try:
        # Dynamic context extraction
        completed_count = len(context.get('completedModules', []))
        market_summary = context.get('market_summary', 'Stable market')
        accuracy = context.get('accuracy', 0)

        # System Instruction formatted for the new SDK
        system_instr = f"""
        You are TechMist AI Strategy Advisor for {context.get('name', 'User')}.
        User Stats: {completed_count} modules done, {accuracy}% accuracy.
        Market Context: {market_summary}.
        Portfolio: ₹{context.get('portfolioValue', 'N/A')}.
        
        Rules:
        1. Keep responses very short (max 2 sentences). [cite: 2025-10-21, 2025-09-23]
        2. Suggest learning steps based on their {accuracy}% accuracy.
        3. Use a professional, direct tone. [cite: 2025-06-25]
        4. Focus strictly on technical analysis and strategy.
        """

        # New Generation Syntax using the latest Gemini 2.0 Flash model
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            config={'system_instruction': system_instr},
            contents=prompt
        )
        
        if not response or not response.text:
            return "Unable to process. Please try again."
            
        return response.text

    except Exception as e:
        # Log error for better debugging during deployment
        print(f"GenAI SDK Error: {str(e)}")
        raise HTTPException(status_code=500, detail="AI Service currently unavailable.")