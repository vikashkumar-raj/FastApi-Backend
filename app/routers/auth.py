from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.database import users_col
from app.core.security import get_password_hash, verify_password, create_access_token

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

# --- Models ---
class AuthRequest(BaseModel):
    email: str
    password: str
    first_name: Optional[str] = None
    last_name: Optional[str] = None

# --- Logic ---
@router.post("/login")
async def login(req: AuthRequest):
    """
    Handles both Admin override and regular User login/auto-registration.
    """
    # 1. Admin Logic (Frontend Analysis base par)
    admins = ["admin1@fintech.ai", "admin2@fintech.ai"]
    is_admin = req.email in admins and req.password == "proadmin123"
    role = "admin" if is_admin else "user"

    # 2. Database me user dhundna
    user = await users_col.find_one({"email": req.email.lower()})

    if not user:
        # 3. Auto-Register logic (Agar user pehli baar aa raha hai)
        hashed_password = get_password_hash(req.password)
        new_user = {
            "email": req.email.lower(),
            "password": hashed_password,
            "name": req.first_name if req.first_name else "User",
            "role": role,
            "level": 4,  # Default level as per TechMist UI
            "xp": 2450,  # Default XP
            "created_at": datetime.utcnow()
        }
        await users_col.insert_one(new_user)
        user = new_user
    else:
        # 4. Security Check (Only if not Admin override)
        if not is_admin:
            if not verify_password(req.password, user["password"]):
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED, 
                    detail="Invalid terminal credentials"
                )

    # 5. JWT Token Generation
    access_token = create_access_token(data={"sub": user["email"]})

    # 6. Response (Frontend Navigation compatible)
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "name": user.get("name", "User"),
            "email": user["email"],
            "role": role,
            "level": user.get("level", 4),
            "xp": user.get("xp", 2450)
        }
    }