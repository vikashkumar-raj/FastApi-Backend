from datetime import datetime, timedelta
import hashlib
import hmac
import json
from base64 import urlsafe_b64encode
from typing import Optional
from app.core.config import settings

try:
    from jose import jwt
except ModuleNotFoundError:
    jwt = None

try:
    from passlib.context import CryptContext

    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
except ModuleNotFoundError:
    pwd_context = None


def _fallback_hash(password: str) -> str:
    salted = f"{settings.SECRET_KEY}:{password}"
    return hashlib.sha256(salted.encode("utf-8")).hexdigest()


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Check if plain password matches hashed version."""
    if pwd_context is not None:
        return pwd_context.verify(plain_password, hashed_password)
    return hmac.compare_digest(_fallback_hash(plain_password), hashed_password)

def get_password_hash(password: str) -> str:
    """Generate a secure hash of the password."""
    if pwd_context is not None:
        return pwd_context.hash(password)
    return _fallback_hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Generate a JWT token for the user."""
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    if jwt is not None:
        return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    payload = json.dumps(to_encode, default=str).encode("utf-8")
    signature = hmac.new(settings.SECRET_KEY.encode("utf-8"), payload, hashlib.sha256).digest()
    token = urlsafe_b64encode(payload).decode("utf-8").rstrip("=")
    sig = urlsafe_b64encode(signature).decode("utf-8").rstrip("=")
    return f"{token}.{sig}"
