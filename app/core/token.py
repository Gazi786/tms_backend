# app/core/token.py

from datetime import datetime, timedelta
import jwt
import os
from dotenv import load_dotenv

from fastapi import HTTPException, Request, Depends
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.users.service import get_force_logout_time, get_user

load_dotenv()

# -----------------------------------------
# ENV VARIABLES
# -----------------------------------------
SECRET_KEY = os.getenv("SECRET_KEY", "access_secret_123")
REFRESH_SECRET_KEY = os.getenv("REFRESH_SECRET_KEY", "refresh_secret_123")
RESET_PASSWORD_SECRET = os.getenv("RESET_PASSWORD_SECRET", "reset_secret_123")

ALGORITHM = os.getenv("ALGORITHM", "HS256")

ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 1440))
REFRESH_TOKEN_EXPIRE_DAYS = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", 7))
RESET_TOKEN_EXPIRE_MINUTES = int(os.getenv("RESET_TOKEN_EXPIRE_MINUTES", 15))


# --------------------------------------------------------
# CREATE ACCESS TOKEN
# --------------------------------------------------------
def create_access_token(data: dict):
    payload = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    payload.update({
        "exp": expire,
        "iat": datetime.utcnow(),   # USED FOR FORCE LOGOUT + PASSWORD RESET
    })

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


# --------------------------------------------------------
# DECODE ACCESS TOKEN + SECURITY CHECKS
# --------------------------------------------------------
def decode_access_token(token: str, db: Session):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user_id = payload.get("user_id")
    issued_at = payload.get("iat")

    if not user_id or not issued_at:
        raise HTTPException(status_code=401, detail="Invalid token format")

    issued_at_dt = datetime.utcfromtimestamp(issued_at)

    # --------------------------------------------------------
    # PASSWORD RESET VALIDATION
    # --------------------------------------------------------
    user = get_user(db, user_id)
    if user and user.last_password_change:
        if issued_at_dt < user.last_password_change:
            raise HTTPException(
                status_code=401,
                detail="Password changed recently. Please login again."
            )

    # --------------------------------------------------------
    # FORCE LOGOUT VALIDATION
    # --------------------------------------------------------
    force_time = get_force_logout_time(db, user_id)
    if force_time and issued_at_dt < force_time:
        raise HTTPException(
            status_code=401,
            detail="Session expired. Please login again."
        )

    return payload


# --------------------------------------------------------
# VERIFY TOKEN (For Protected Routes)
# --------------------------------------------------------
def verify_token(request: Request, db: Session = Depends(get_db)):
    auth = request.headers.get("Authorization")

    if not auth:
        raise HTTPException(status_code=401, detail="Missing bearer token")

    if not auth.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Invalid token format")

    token = auth.split(" ")[1].strip()

    return decode_access_token(token, db)


# --------------------------------------------------------
# CREATE RESET PASSWORD TOKEN
# --------------------------------------------------------
def create_reset_password_token(user_id: int):
    payload = {
        "sub": str(user_id),
        "purpose": "reset_password",
        "exp": datetime.utcnow() + timedelta(minutes=RESET_TOKEN_EXPIRE_MINUTES),
        "iat": datetime.utcnow(),
    }

    return jwt.encode(payload, RESET_PASSWORD_SECRET, algorithm=ALGORITHM)


# --------------------------------------------------------
# DECODE RESET PASSWORD TOKEN
# --------------------------------------------------------
def decode_reset_password_token(token: str):
    try:
        return jwt.decode(token, RESET_PASSWORD_SECRET, algorithms=[ALGORITHM])
    except:
        raise HTTPException(status_code=401, detail="Invalid or expired reset token")
