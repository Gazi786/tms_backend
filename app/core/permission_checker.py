# app/core/permission_checker.py

from fastapi import HTTPException
from typing import List

from app.core.token import decode_access_token
from app.users.models import User
from app.models.role_permission_model import RolePermissionModel


def get_user_permissions(user_id: int) -> List[str]:
    user = User.get_user_by_id(user_id)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid user")

    role_id = user.get("role_id")
    if not role_id:
        return []

    permissions = RolePermissionModel.get_permissions_by_role(role_id)
    return [p["permission_name"] for p in permissions]


def assert_user_has_permission(token_payload: dict, required_permission: str):
    if not token_payload:
        raise HTTPException(status_code=401, detail="Invalid token payload")

    user_id = token_payload.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token payload")

    user_permissions = get_user_permissions(user_id)

    if required_permission not in user_permissions:
        raise HTTPException(
            status_code=403,
            detail=f"Access Denied: Missing permission '{required_permission}'"
        )

    return True
