# schemas/permission_schema.py
from pydantic import BaseModel
from typing import Optional
from datetime import datetime


# ---------------------------------------------------------
# SCHEMA: Create Permission
# ---------------------------------------------------------
class PermissionCreate(BaseModel):
    module_name: str
    permission_name: str
    description: Optional[str] = None


# ---------------------------------------------------------
# SCHEMA: Update Permission
# ---------------------------------------------------------
class PermissionUpdate(BaseModel):
    module_name: Optional[str] = None
    permission_name: Optional[str] = None
    description: Optional[str] = None


# ---------------------------------------------------------
# SCHEMA: Permission Response
# ---------------------------------------------------------
class PermissionResponse(BaseModel):
    id: int
    module_name: str
    permission_name: str
    description: Optional[str]
    created_at: datetime

    class Config:
        orm_mode = True
