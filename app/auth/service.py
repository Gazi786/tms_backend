# app/auth/service.py

from sqlalchemy.orm import Session
from fastapi import HTTPException, Request
from datetime import datetime, timedelta
import jwt

from app.users.models import User
from app.core.hashing import verify_password
from app.audit.service import log_action   # <-- Audit log

SECRET_KEY = "SUPER_SECRET_KEY_CHANGE_THIS"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def login_user(db: Session, email: str, password: str, request: Request):
    user = db.query(User).filter(User.email == email).first()

    # -----------------------------------------------
    # LOGIN FAILED (Email)
    # -----------------------------------------------
    if not user:
        log_action(
            db=db,
            user_id=None,
            action="auth.login.failed",
            module_name="auth",
            old_value={"email": email},
            new_value={"error": "Invalid email"},
            ip_address=request.client.host,
            user_agent=request.headers.get("User-Agent")
        )
        raise HTTPException(status_code=400, detail="Invalid email or password")

    # -----------------------------------------------
    # LOGIN FAILED (Password)
    # -----------------------------------------------
    if not verify_password(password, user.password_hash):
        log_action(
            db=db,
            user_id=user.id,
            action="auth.login.failed",
            module_name="auth",
            old_value={"email": email},
            new_value={"error": "Invalid password"},
            ip_address=request.client.host,
            user_agent=request.headers.get("User-Agent")
        )
        raise HTTPException(status_code=400, detail="Invalid email or password")

    # -----------------------------------------------
    # SUCCESS LOGIN
    # -----------------------------------------------
    log_action(
        db=db,
        user_id=user.id,
        action="auth.login.success",
        module_name="auth",
        old_value=None,
        new_value={"message": "Login successful"},
        ip_address=request.client.host,
        user_agent=request.headers.get("User-Agent")
    )

    token = create_access_token({
        "sub": str(user.id),
        "role": user.role_id
    })

    return token
