# app/auth/routes.py

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
from datetime import datetime
import os

from app.core.db import get_db
from app.core.security import verify_password
from app.core.token import (
    create_access_token,
    create_reset_password_token,
    decode_reset_password_token,
    verify_token
)
from app.users.service import get_user_by_email, change_password
from app.users.models import User
from app.users.schemas import LoginSchema, ForgotPasswordSchema, ResetPasswordSchema

from app.audit.decorator import audit

# ❌ REMOVE prefix="/auth"
router = APIRouter(tags=["Auth"])

FRONTEND_URL = os.getenv("FRONTEND_URL", "https://tms-frontend.com")


# -------------------------------------------------------
# LOGIN
# -------------------------------------------------------
@router.post("/login")
@audit("auth.login.success", module="auth")
async def login(request: Request, data: LoginSchema, db: Session = Depends(get_db)):
    user = get_user_by_email(db, data.email)

    if not user:
        from app.audit.service import log_action
        log_action(
            db=db,
            user_id=None,
            action="auth.login.failed",
            module_name="auth",
            old_value={"email": data.email},
            new_value={"error": "Invalid email"},
            ip_address=request.client.host,
            user_agent=request.headers.get("User-Agent")
        )
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if not verify_password(data.password, user.password_hash):
        from app.audit.service import log_action
        log_action(
            db=db,
            user_id=user.id,
            action="auth.login.failed",
            module_name="auth",
            old_value={"email": data.email},
            new_value={"error": "Invalid password"},
            ip_address=request.client.host,
            user_agent=request.headers.get("User-Agent")
        )
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token({"user_id": user.id})

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "full_name": user.full_name,
            "email": user.email,
            "role_id": user.role_id,
            "is_active": user.is_active
        }
    }


# -------------------------------------------------------
# CHECK TOKEN
# -------------------------------------------------------
@router.get("/check-token")
def check_token(request: Request, token_data: dict = Depends(verify_token)):
    return {
        "valid": True,
        "user_id": token_data.get("user_id")
    }


# -------------------------------------------------------
# FORGOT PASSWORD
# -------------------------------------------------------
@router.post("/forgot-password")
@audit("auth.reset.request", module="auth")
async def forgot_password(request: Request, data: ForgotPasswordSchema, db: Session = Depends(get_db)):
    user = get_user_by_email(db, data.email)

    if not user:
        raise HTTPException(status_code=404, detail="Email not registered")

    reset_token = create_reset_password_token(user.id)
    reset_link = f"{FRONTEND_URL}/reset-password?token={reset_token}"

    return {
        "success": True,
        "message": "Password reset link generated successfully",
        "reset_link": reset_link
    }


# -------------------------------------------------------
# RESET PASSWORD
# -------------------------------------------------------
@router.post("/reset-password")
@audit("auth.reset.success", module="auth")
async def reset_password(request: Request, data: ResetPasswordSchema, db: Session = Depends(get_db)):

    try:
        payload = decode_reset_password_token(data.token)
        user_id = int(payload["sub"])
    except:
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=400, detail="User not found")

    change_password(db, user, data.new_password)

    user.last_password_change = datetime.utcnow()
    db.commit()

    return {
        "success": True,
        "message": "Password reset successful"
    }
