# app/core/security.py

from fastapi import HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from datetime import datetime
from app.core.token import decode_access_token
from app.core.db import get_db
from app.users.models import User

# OAuth2 config
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# Password hashing engine
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ---------------------------------------------------
# PASSWORD HASHING
# ---------------------------------------------------
def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


# ---------------------------------------------------
# TOKEN VERIFICATION (with password-reset invalidation)
# ---------------------------------------------------
def verify_token(token: str, db: Session = Depends(get_db)):
    """
    Validates JWT token & ensures it was issued AFTER last password change.
    """
    try:
        payload = decode_access_token(token)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    user_id = payload.get("sub")
    issued_at = payload.get("iat")   # <== MUST exist

    if user_id is None or issued_at is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token structure",
        )

    user = db.query(User).filter(User.id == int(user_id)).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )

    # -----------------------------------------
    # 🔥 Invalidate old tokens after password reset
    # -----------------------------------------
    if user.last_password_change:
        # convert to timestamp for comparison
        last_change_ts = user.last_password_change.timestamp()

        if issued_at < last_change_ts:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Session expired — please login again",
            )

    return payload
