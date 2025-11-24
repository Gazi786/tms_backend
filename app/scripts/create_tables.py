# scripts/create_tables.py

from app.core.db import Base, engine

# Import all ORM models
from app.models.role_orm import Role
from app.models.permission_orm import Permission
from app.models.role_permission_orm import RolePermission

print(" Creating tables...")

Base.metadata.create_all(bind=engine)

print("Tables created successfully!")
