# schemas/role_schema.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


# ---------------------------------------------------------
# SCHEMA: Create Role
# ---------------------------------------------------------
class RoleCreate(BaseModel):
    name: str
    description: Optional[str] = None


# ---------------------------------------------------------
# SCHEMA: Update Role
# ---------------------------------------------------------
class RoleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None


# ---------------------------------------------------------
# SCHEMA: Role Response
# ---------------------------------------------------------
class RoleResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    created_at: datetime

    class Config:
        orm_mode = True
