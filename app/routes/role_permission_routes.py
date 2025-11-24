# app/routes/role_permission_routes.py
from fastapi import APIRouter, HTTPException, Depends, Request
from typing import List
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.middleware.rbac import require_permission
from app.audit.decorator import audit
from app.core.security import verify_token

from app.models.role_orm import Role as RoleORM
from app.models.permission_orm import Permission as PermissionORM
from app.models.role_permission_orm import RolePermission as RolePermissionORM

router = APIRouter()


@router.post("/{role_id}", dependencies=[Depends(require_permission("role_permission.assign"))])
@audit("role_permission.assign", module="role_permissions")
async def assign_permissions_to_role(request: Request, role_id: int, permission_ids: List[int], db: Session = Depends(get_db), token_data: dict = Depends(verify_token)):
    role = db.query(RoleORM).filter(RoleORM.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    # validate permission ids
    existing_ids = {p.id for p in db.query(PermissionORM).all()}
    for pid in permission_ids:
        if pid not in existing_ids:
            raise HTTPException(status_code=400, detail=f"Invalid Permission ID: {pid}")

    # remove old mappings
    db.query(RolePermissionORM).filter(RolePermissionORM.role_id == role_id).delete()
    # insert new
    for pid in permission_ids:
        rp = RolePermissionORM(role_id=role_id, permission_id=pid)
        db.add(rp)

    db.commit()
    return {"message": "Permissions assigned successfully", "role_id": role_id}


@router.get("/{role_id}", dependencies=[Depends(require_permission("role_permission.view"))])
@audit("role_permission.view", module="role_permissions")
async def get_role_permissions(request: Request, role_id: int, db: Session = Depends(get_db), token_data: dict = Depends(verify_token)):
    role = db.query(RoleORM).filter(RoleORM.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    rows = (
        db.query(RolePermissionORM)
        .join(PermissionORM, RolePermissionORM.permission_id == PermissionORM.id)
        .filter(RolePermissionORM.role_id == role_id)
        .all()
    )

    # return permission details
    perms = []
    for r in rows:
        perms.append({
            "permission_id": r.permission.id,
            "module_name": r.permission.module_name,
            "permission_name": r.permission.permission_name,
            "description": r.permission.description
        })

    return {"role_id": role_id, "role_name": role.name, "permissions": perms}
