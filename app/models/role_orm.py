# app/models/role_orm.py
from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.db import Base  # use the project's Base (adjust if different)

class Role(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, unique=True)
    description = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # relationship to role_permissions
    role_permissions = relationship("RolePermission", back_populates="role", cascade="all, delete-orphan")
