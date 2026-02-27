from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# Saare Routers ka single point import
from app.routers import (
    auth, 
    ai_advisor, 
    dashboard, 
    learning, 
    market, 
    playground
)

# App Initialization with brand name
app = FastAPI(
    title="Fin-Tech AI Neural Wealth OS",
    description="Institutional-grade AI Trading & Learning Terminal",
    version="2.0.0-Beta"
)

# --- CORS Configuration ---
# React frontend aur mobile apps ke liye safe connection setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Production me ise specific URL se replace karein
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Router Registration ---
# Har feature module ko specific prefix ke sath include kiya gaya hai
app.include_router(auth.router)
app.include_router(ai_advisor.router)
app.include_router(dashboard.router)
app.include_router(learning.router)
app.include_router(market.router)
app.include_router(playground.router)

# --- System Status Endpoints ---

@app.get("/")
async def home():
    """Root endpoint for quick terminal status check."""
    return {
        "status": "Neural Terminal Active",
        "brand": "TechMist",
        "system_clock": "Synced"
    }

@app.get("/health")
async def health_check():
    """Detailed health check for deployment monitoring."""
    return {
        "status": "Online",
        "version": "2.0.0-Beta",
        "active_modules": [
            "Authentication", "AI Advisor", "Market Intelligence", 
            "Learning Path", "Trading Playground"
        ]
    }