# app/routes/role_routes.py
from fastapi import APIRouter, HTTPException, Depends, Request
from typing import List
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.security import verify_token
from app.middleware.rbac import require_permission
from app.audit.decorator import audit

from app.models.role_orm import Role
from app.models.role_orm import Role as RoleModelORM
from app.schemas.role_schema import RoleCreate, RoleUpdate, RoleResponse
from app.models.role_orm import Role as RoleORM  # alias for clarity

router = APIRouter()


@router.post("/", response_model=RoleResponse,
             dependencies=[Depends(require_permission("roles.create"))])
@audit("roles.create", module="roles")
async def create_role(request: Request, data: RoleCreate, db: Session = Depends(get_db), token_data: dict = Depends(verify_token)):
    # duplicate check
    existing = db.query(RoleORM).filter(RoleORM.name.ilike(data.name)).first()
    if existing:
        raise HTTPException(status_code=400, detail="Role already exists")

    role = RoleORM(name=data.name, description=data.description)
    db.add(role)
    db.commit()
    db.refresh(role)
    return role


@router.get("/", response_model=List[RoleResponse],
            dependencies=[Depends(require_permission("roles.list"))])
@audit("roles.list", module="roles")
async def list_roles(request: Request, db: Session = Depends(get_db), token_data: dict = Depends(verify_token)):
    return db.query(RoleORM).order_by(RoleORM.id.desc()).all()


@router.get("/{role_id}", response_model=RoleResponse,
            dependencies=[Depends(require_permission("roles.view"))])
@audit("roles.view", module="roles")
async def get_role(request: Request, role_id: int, db: Session = Depends(get_db), token_data: dict = Depends(verify_token)):
    role = db.query(RoleORM).filter(RoleORM.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")
    return role


@router.put("/{role_id}", dependencies=[Depends(require_permission("roles.update"))])
@audit("roles.update", module="roles")
async def update_role(request: Request, role_id: int, data: RoleUpdate, db: Session = Depends(get_db), token_data: dict = Depends(verify_token)):
    role = db.query(RoleORM).filter(RoleORM.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    if data.name is not None:
        role.name = data.name
    if data.description is not None:
        role.description = data.description

    db.add(role)
    db.commit()
    db.refresh(role)
    return {"message": "Role updated successfully"}


@router.delete("/{role_id}", dependencies=[Depends(require_permission("roles.delete"))])
@audit("roles.delete", module="roles")
async def delete_role(request: Request, role_id: int, db: Session = Depends(get_db), token_data: dict = Depends(verify_token)):
    role = db.query(RoleORM).filter(RoleORM.id == role_id).first()
    if not role:
        raise HTTPException(status_code=404, detail="Role not found")

    db.delete(role)
    db.commit()
    return {"message": "Role deleted successfully"}
