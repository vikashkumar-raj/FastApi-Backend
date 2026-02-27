from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from app.database import users_col  # Database connection

router = APIRouter(prefix="/api/learning", tags=["Learning"])

# --- Models ---
class QuizSubmission(BaseModel):
    email: str
    course_id: int
    score: int
    is_correct: bool

# --- Combined Course Data (Frontend Sync) ---
# Ye data aapke React 'Learning' component se match karta hai
COURSES = [
    {
        "id": 1,
        "title": "Market Foundations",
        "xp": 100,
        "level": "Beginner",
        "duration": "45 min",
        "category": "Fundamentals"
    },
    {
        "id": 2,
        "title": "Technical Analysis Pro",
        "xp": 150,
        "level": "Intermediate",
        "duration": "60 min",
        "category": "Technical Analysis"
    },
    {
        "id": 3,
        "title": "Price Action Mastery",
        "xp": 200,
        "level": "Advanced",
        "duration": "75 min",
        "category": "Price Action"
    }
]

# --- Endpoints ---

@router.get("/courses")
async def get_all_courses(level: Optional[str] = None):
    """
    Frontend filters ke liye courses return karta hai.
    """
    if level and level != "all":
        return [c for c in COURSES if c["level"] == level]
    return COURSES

@router.post("/update-progress")
async def update_progress(submission: QuizSubmission):
    """
    Quiz result verify karke User ka XP aur Level update karta hai.
    """
    if not submission.is_correct:
        return {"status": "failed", "message": "Incorrect answer, try again."}

    # User ko dhundna
    user = await users_col.find_one({"email": submission.email})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Level logic: Har 100 points par level up
    new_xp = user.get("xp", 0) + submission.score
    new_level = (new_xp // 100) + 1

    await users_col.update_one(
        {"email": submission.email},
        {"$set": {"xp": new_xp, "level": new_level}}
    )

    return {
        "status": "success",
        "current_xp": new_xp,
        "current_level": new_level,
        "message": "XP updated successfully!"
    }

@router.get("/module/{module_id}")
async def get_module_details(module_id: int):
    """
    Specific module ki details fetch karta hai.
    """
    course = next((c for c in COURSES if c["id"] == module_id), None)
    if not course:
        raise HTTPException(status_code=404, detail="Module not found")
    return course