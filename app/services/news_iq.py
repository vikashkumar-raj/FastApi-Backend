import random
import requests
import google.generativeai as genai
from app.core.config import settings
from fastapi import HTTPException

# Gemini Configuration
genai.configure(api_key=settings.GEMINI_API_KEY)

def get_realtime_market_news():
    """
    Finnhub API se latest market news fetch karta hai.
    """
    try:
        url = f"https://finnhub.io/api/v1/news?category=general&token={settings.FINNHUB_API_KEY}"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            return response.json()[:10]  # Latest 10 news items fetch honge
        return []
    except Exception as e:
        print(f"Finnhub Error: {str(e)}")
        return []

def analyze_news_impact_ml(title: str, summary: str):
    """
    ML logic se impact aur signal score calculate karta hai.
    """
    # ML model loading logic yahan aayega (placeholder used)
    impact_score = random.randint(10, 95)
    sentiment = "Positive" if impact_score > 60 else "Negative" if impact_score < 40 else "Neutral"
    
    return {
        "impact_score": impact_score,
        "signal_iq": "High" if impact_score > 80 else "Medium",
        "ml_sentiment": sentiment
    }

async def analyze_news_with_ai(headline: str, summary: str):
    """
    Gemini AI se detailed par short insights generate karta hai.
    """
    try:
        model = genai.GenerativeModel('gemini-pro')
        
        # Short instruction prompt
        prompt = f"""
        Analyze Finnhub news: '{headline}'
        Summary: '{summary}'
        Return only JSON: {{'sentiment': 'Positive/Negative', 'impact_score': '1-10', 'insight': 'max 1 sentence'}}
        """
        
        response = model.generate_content(prompt)
        
        if response and response.text:
            return response.text
        return "Insight unavailable."
        
    except Exception as e:
        print(f"Gemini Error: {str(e)}")
        return "AI analysis failed."