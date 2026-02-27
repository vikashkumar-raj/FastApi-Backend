from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.chat_engine import process_chat_query

router = APIRouter(prefix="/ai-chat", tags=["AI Chatbot"])

class ChatRequest(BaseModel):
    message: str
    user_id: str

@router.post("/query")
async def chat_with_ai(request: ChatRequest):
    try:
        # Chat logic call karna
        response = process_chat_query(request.message)
        return {"response": response, "status": "AI_Processed"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat Error: {str(e)}")