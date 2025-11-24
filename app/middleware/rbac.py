# app/middleware/rbac.py

from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Callable

from app.core.token import decode_access_token
from app.core.permission_checker import assert_user_has_permission

security = HTTPBearer(auto_error=False)


def require_permission(permission_name: str) -> Callable:

    async def dependency(credentials: HTTPAuthorizationCredentials = Depends(security)):

        if credentials is None or credentials.scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Missing bearer token")

        token = credentials.credentials

        try:
            payload = decode_access_token(token)
        except:
            raise HTTPException(status_code=401, detail="Invalid or expired token")

        assert_user_has_permission(payload, permission_name)

        return payload  # if route wants user info

    return dependency
