from fastapi import APIRouter, HTTPException
import random
import requests
from typing import List, Optional
from app.core.config import settings
from app.services.news_iq import (
    get_realtime_market_news, 
    analyze_news_impact_ml
)

router = APIRouter(prefix="/api/market", tags=["Market Data & Intelligence"])

# --- Market Data Endpoints (For Dashboard & Playground) ---

@router.get("/ticker/{symbol}")
async def get_ticker_data(symbol: str):
    """
    Mock data for institutional terminal feel in Dashboard.
    """
    current_price = random.uniform(150, 2500)
    change = random.uniform(-5, 5)
    
    return {
        "symbol": symbol.upper(),
        "price": round(current_price, 2),
        "change_percent": f"{round(change, 2)}%",
        "volume": f"{round(random.uniform(1, 10), 1)}M",
        "market_status": "OPEN"
    }

@router.get("/trending")
async def get_trending_stocks():
    """
    Trending stocks list for the Sidebar.
    """
    stocks = ["RELIANCE", "TATASTEEL", "NVIDIA", "AAPL", "TSLA"]
    return [{"symbol": s, "price": round(random.uniform(100, 3000), 2)} for s in stocks]

# --- News Intelligence Endpoints (For NewsIntelligence.jsx) ---

@router.get("/news")
async def get_live_market_intelligence(sentiment: str = "all", impact: str = "all"):
    """
    Finnhub + ML Pipeline. Latest news fetch karke dashboard compatibility ke liye format karta hai.
    """
    try:
        raw_news = get_realtime_market_news()
        processed_feed = []
        
        for item in raw_news:
            headline = item.get("headline", "")
            summary = item.get("summary", "")
            
            # ML Logic call from news_iq service
            ml_analysis = analyze_news_impact_ml(headline, summary)
            
            processed_feed.append({
                "id": item.get("id"),
                "title": headline,
                "sentiment": ml_analysis["ml_sentiment"], # ML Predicted
                "impact": ml_analysis["signal_iq"],       # High/Medium/Low
                "time": "JUST NOW",
                "description": summary,
                "score": str(ml_analysis["impact_score"]),
                "correlation": random.randint(70, 98),
                "affectedSectors": ["Banking", "Tech", "Finance"],
                "priceImpact": f"{random.uniform(-3.0, 3.0):.1f}%",
                "chartData": [random.randint(30, 90) for _ in range(12)],
                "path": "M0,80 L50,85 L100,90 L200,40 L300,70 L400,85", # For GSAP SVG Animation
                "url": item.get("url"),
                "source": item.get("source")
            })
        
        # Filtering logic for Frontend Filter Bar
        if sentiment != "all":
            processed_feed = [n for n in processed_feed if n["sentiment"].lower() == sentiment.lower()]
        if impact != "all":
            processed_feed = [n for n in processed_feed if n["impact"].lower() == impact.lower()]
            
        return processed_feed

    except Exception as e:
        print(f"Market Router Error: {str(e)}")
        raise HTTPException(status_code=500, detail="Intelligence terminal offline.")