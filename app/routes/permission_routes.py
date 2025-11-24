# app/routes/permission_routes.py
from fastapi import APIRouter, HTTPException, Depends, Request
from typing import List
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.middleware.rbac import require_permission
from app.audit.decorator import audit
from app.core.security import verify_token

from app.models.permission_orm import Permission as PermissionORM
from app.schemas.permission_schema import PermissionCreate, PermissionUpdate, PermissionResponse

router = APIRouter()


@router.post("/", response_model=PermissionResponse,
             dependencies=[Depends(require_permission("permissions.create"))])
@audit("permissions.create", module="permissions")
async def create_permission(request: Request, payload: PermissionCreate, db: Session = Depends(get_db), token_data: dict = Depends(verify_token)):
    existing = db.query(PermissionORM).filter(PermissionORM.permission_name.ilike(payload.permission_name)).first()
    if existing:
        raise HTTPException(status_code=400, detail="Permission already exists")

    perm = PermissionORM(module_name=payload.module_name, permission_name=payload.permission_name, description=payload.description)
    db.add(perm)
    db.commit()
    db.refresh(perm)
    return perm


@router.get("/", response_model=List[PermissionResponse],
            dependencies=[Depends(require_permission("permissions.list"))])
@audit("permissions.list", module="permissions")
async def get_permissions(request: Request, db: Session = Depends(get_db), token_data: dict = Depends(verify_token)):
    return db.query(PermissionORM).order_by(PermissionORM.id.desc()).all()


@router.get("/{permission_id}", response_model=PermissionResponse,
            dependencies=[Depends(require_permission("permissions.view"))])
@audit("permissions.view", module="permissions")
async def get_permission(request: Request, permission_id: int, db: Session = Depends(get_db), token_data: dict = Depends(verify_token)):
    perm = db.query(PermissionORM).filter(PermissionORM.id == permission_id).first()
    if not perm:
        raise HTTPException(status_code=404, detail="Permission not found")
    return perm


@router.put("/{permission_id}", dependencies=[Depends(require_permission("permissions.update"))])
@audit("permissions.update", module="permissions")
async def update_permission(request: Request, permission_id: int, payload: PermissionUpdate, db: Session = Depends(get_db), token_data: dict = Depends(verify_token)):
    perm = db.query(PermissionORM).filter(PermissionORM.id == permission_id).first()
    if not perm:
        raise HTTPException(status_code=404, detail="Permission not found")

    if payload.module_name is not None:
        perm.module_name = payload.module_name
    if payload.permission_name is not None:
        perm.permission_name = payload.permission_name
    if payload.description is not None:
        perm.description = payload.description

    db.add(perm)
    db.commit()
    db.refresh(perm)
    return {"message": "Permission updated successfully"}


@router.delete("/{permission_id}", dependencies=[Depends(require_permission("permissions.delete"))])
@audit("permissions.delete", module="permissions")
async def delete_permission(request: Request, permission_id: int, db: Session = Depends(get_db), token_data: dict = Depends(verify_token)):
    perm = db.query(PermissionORM).filter(PermissionORM.id == permission_id).first()
    if not perm:
        raise HTTPException(status_code=404, detail="Permission not found")

    db.delete(perm)
    db.commit()
    return {"message": "Permission deleted successfully"}
