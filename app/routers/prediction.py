from fastapi import APIRouter, HTTPException
from datetime import datetime

# Absolute imports use karein (Yeh zyada stable hai)
from app.models.prediction import StockPrediction 
from app.services.analyzer import analyze_prediction 
from app.database import db

router = APIRouter(prefix="/predict", tags=["Prediction Playground"])

@router.post("/submit")
async def submit_prediction(prediction: StockPrediction):
    try:
        # Pydantic model ko dictionary mein convert karna
        prediction_doc = prediction.dict()
        prediction_doc["created_at"] = datetime.utcnow()

        # ML/AI analysis function call
        ai_result = analyze_prediction(
            ticker=prediction.ticker,
            target_price=prediction.target_price,
            price_direction=prediction.price_direction,
        )

        prediction_doc["ai_analysis"] = ai_result
        
        # MongoDB mein save karna
        result = await db.predictions.insert_one(prediction_doc)

        return {
            "status": "success",
            "prediction_id": str(result.inserted_id),
            "ticker": prediction.ticker,
            "ai_analysis": ai_result,
        }

    except Exception as e:
        # Error detail ko string mein convert karke bhejna
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")

@router.get("/active-signals")
async def get_active_signals():
    try:
        # Latest 5 signals fetch karna
        cursor = db.predictions.find().sort("created_at", -1).limit(5)
        signals = await cursor.to_list(length=5)
        
        for signal in signals:
            signal["_id"] = str(signal["_id"]) # ObjectId ko JSON compatible banana
            
        return signals

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Signal fetch error: {str(e)}")
