# app/users/service.py

from sqlalchemy.orm import Session
from typing import Optional, Tuple
from datetime import datetime

from app.users import models, schemas
from app.core.hashing import hash_password


def get_user_by_email(db: Session, email: str) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.email == email).first()


def get_user(db: Session, user_id: int) -> Optional[models.User]:
    return db.query(models.User).filter(models.User.id == user_id).first()


def list_users(
    db: Session,
    skip: int = 0,
    limit: int = 50,
    search: Optional[str] = None
) -> Tuple[int, list]:

    q = db.query(models.User)

    if search:
        like = f"%{search}%"
        q = q.filter(
            (models.User.email.ilike(like)) |
            (models.User.full_name.ilike(like))
        )

    total = q.count()
    items = q.offset(skip).limit(limit).all()
    return total, items


def create_user(db: Session, user_in: schemas.UserCreate) -> models.User:
    hashed = hash_password(user_in.password)

    db_user = models.User(
        full_name=user_in.full_name,
        email=user_in.email,
        password_hash=hashed,
        is_active=user_in.is_active,
        role_id=user_in.role_id
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user(db: Session, user: models.User, user_in: schemas.UserUpdate) -> models.User:
    update_data = user_in.dict(exclude_unset=True)

    for field, value in update_data.items():
        setattr(user, field, value)

    db.add(user)
    db.commit()
    db.refresh(user)
    return user


# ---------------------------------------------------------
# CHANGE PASSWORD + token invalidation
# ---------------------------------------------------------
def change_password(db: Session, user: models.User, new_password: str):
    user.password_hash = hash_password(new_password)
    user.last_password_change = datetime.utcnow()  # Invalidate old tokens

    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def deactivate_user(db: Session, user: models.User):
    user.is_active = False

    db.add(user)
    db.commit()
    db.refresh(user)
    return user


# ---------------------------------------------------------
# FORCE LOGOUT (Admin Feature)
# ---------------------------------------------------------
def force_logout(db: Session, user: models.User):
    """
    Admin can force logout a user by updating force_logout_at.
    Any token issued before this timestamp becomes invalid.
    """
    user.force_logout_at = datetime.utcnow()   # Mark time of logout

    db.add(user)
    db.commit()
    db.refresh(user)
    return user


# ---------------------------------------------------------
# GET FORCE LOGOUT TIME (Used by token decoder)
# ---------------------------------------------------------
def get_force_logout_time(db: Session, user_id: int):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    return user.force_logout_at if user else None
