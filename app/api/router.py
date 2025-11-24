from fastapi import APIRouter

from app.users.routes import router as users_router
from app.auth.routes import router as auth_router

from app.routes.role_routes import router as role_router
from app.routes.permission_routes import router as permission_router
from app.routes.role_permission_routes import router as role_permission_router
from app.notifications.routes import router as notifications_router

# (NEW) Audit Logs Route
from app.audit.routes import router as audit_router


router = APIRouter()

# Auth module (with prefix)
router.include_router(auth_router, prefix="/auth", tags=["Auth"])

# Users
router.include_router(users_router, prefix="/users", tags=["Users"])

# Roles / Permissions
router.include_router(role_router, prefix="/roles", tags=["Roles"])
router.include_router(permission_router, prefix="/permissions", tags=["Permissions"])
router.include_router(role_permission_router, prefix="/role-permissions", tags=["Role Permissions"])

# Notifications
router.include_router(notifications_router, prefix="/notifications", tags=["Notifications"])

# Audit Logs (optional but recommended)
router.include_router(audit_router, prefix="/audit", tags=["Audit"])
