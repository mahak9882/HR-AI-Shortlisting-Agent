"""
JWT Authentication module.
Simple username/password auth with JWT tokens.
In production: replace hardcoded user with a proper user store + bcrypt hashing.
"""
 
import logging
from datetime import datetime, timedelta
from typing import Optional
 
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
 
from config import get_settings
 
logger   = logging.getLogger(__name__)
settings = get_settings()
 
pwd_ctx  = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
oauth2   = OAuth2PasswordBearer(tokenUrl="/api/auth/token")
 
# ── Demo user store (replace with DB in production) ───────────────────────────
DEMO_USERS = {
    "hr_admin": {
        "username": "hr_admin",
        "hashed_password": pwd_ctx.hash("admin123"),   # Change before going live
        "role": "admin",
    }
}
 
 
def verify_password(plain: str, hashed: str) -> bool:
    return pwd_ctx.verify(plain, hashed)


def authenticate_user(username: str, password: str):
    """Authenticate a user."""
    user = DEMO_USERS.get(username)
    if not user:
        return False
    if not verify_password(password, user["hashed_password"]):
        return False
    return user


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    payload = data.copy()
    expire  = datetime.utcnow() + (expires_delta or timedelta(minutes=settings.jwt_expire_minutes))
    payload["exp"] = expire
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)
 
 
def authenticate_user(username: str, password: str) -> Optional[dict]:
    user = DEMO_USERS.get(username)
    if not user or not verify_password(password, user["hashed_password"]):
        return None
    return user
 
 
async def get_current_user(token: str = Depends(oauth2)) -> dict:
    """FastAPI dependency — validates JWT and returns user dict."""
    credentials_exc = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload  = jwt.decode(token, settings.jwt_secret_key, algorithms=[settings.jwt_algorithm])
        username = payload.get("sub")
        if not username:
            raise credentials_exc
        user = DEMO_USERS.get(username)
        if not user:
            raise credentials_exc
        return user
    except JWTError:
        raise credentials_exc
"""Auth routes — POST /api/auth/token"""

from fastapi import APIRouter, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import Depends

from schemas import TokenResponse

router = APIRouter()


@router.post("/token", response_model=TokenResponse)
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """Issue a JWT access token."""
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(401, "Incorrect username or password")
    token = create_access_token({"sub": user["username"], "role": user["role"]})
    return {"access_token": token, "token_type": "bearer"}