# app/users/routes.py

from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.security import verify_token
from app.middleware.rbac import require_permission
from app.users import schemas, service
from app.audit.decorator import audit   # <-- NEW IMPORT

router = APIRouter(tags=["Users"])   # prefix handled by api/router.py


# -----------------------------------------------------------
# CREATE USER
# -----------------------------------------------------------
@router.post("/", response_model=schemas.UserResponse,
             dependencies=[Depends(require_permission("users.create"))])
@audit("users.create", module="users")
async def create_new_user(
    request: Request,
    data: schemas.UserCreate,
    db: Session = Depends(get_db),
    token_data: dict = Depends(verify_token)
):
    existing = service.get_user_by_email(db, data.email)
    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")

    return service.create_user(db, data)


# -----------------------------------------------------------
# LIST USERS
# -----------------------------------------------------------
@router.get("/", response_model=schemas.UserListResponse,
            dependencies=[Depends(require_permission("users.view"))])
@audit("users.list", module="users")
async def list_users(
    request: Request,
    search: str | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    token_data: dict = Depends(verify_token)
):
    total, items = service.list_users(db, skip, limit, search)
    return {"total": total, "items": items}


# -----------------------------------------------------------
# GET SINGLE USER
# -----------------------------------------------------------
@router.get("/{user_id}", response_model=schemas.UserResponse,
            dependencies=[Depends(require_permission("users.view"))])
@audit("users.view", module="users")
async def get_user_by_id(
    request: Request,
    user_id: int,
    db: Session = Depends(get_db),
    token_data: dict = Depends(verify_token)
):
    user = service.get_user(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


# -----------------------------------------------------------
# UPDATE USER
# -----------------------------------------------------------
@router.put("/{user_id}", response_model=schemas.UserResponse,
            dependencies=[Depends(require_permission("users.update"))])
@audit("users.update", module="users")
async def update_user_by_id(
    request: Request,
    user_id: int,
    data: schemas.UserUpdate,
    db: Session = Depends(get_db),
    token_data: dict = Depends(verify_token)
):
    user = service.get_user(db, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return service.update_user(db, user, data)


# -----------------------------------------------------------
# DEACTIVATE USER
# -----------------------------------------------------------
@router.patch("/{user_id}/status",
              dependencies=[Depends(require_permission("users.deactivate"))])
@audit("users.deactivate", module="users")
async def deactivate_user(
    request: Request,
    user_id: int,
    db: Session = Depends(get_db),
    token_data: dict = Depends(verify_token)
):
    user = service.get_user(db, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    service.deactivate_user(db, user)
    return {"success": True}


# -----------------------------------------------------------
# ⭐ FORCE LOGOUT USER (ADMIN FEATURE)
# -----------------------------------------------------------
@router.post("/{user_id}/force-logout",
             dependencies=[Depends(require_permission("users.force_logout"))])
@audit("users.force_logout", module="users")
async def force_logout_user(
    request: Request,
    user_id: int,
    db: Session = Depends(get_db),
    token_data: dict = Depends(verify_token)
):
    user = service.get_user(db, user_id)

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    service.force_logout(db, user)

    return {"message": "User successfully logged out (forced)"}
