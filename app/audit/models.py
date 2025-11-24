# app/audit/models.py

from sqlalchemy import Column, Integer, String, DateTime, Text
from datetime import datetime

from app.core.db import Base   # <- IMPORTANT FIX (use global Base)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)

    # Which user performed action?
    user_id = Column(Integer, nullable=True)

    # Example: "users.create", "roles.update", "auth.login"
    action = Column(String(150), nullable=False)

    # Example: "users", "roles", "permissions"
    module_name = Column(String(100), nullable=False)

    # Old + New values (JSON string)
    old_value = Column(Text, nullable=True)
    new_value = Column(Text, nullable=True)

    # Extra fields
    ip_address = Column(String(50), nullable=True)
    user_agent = Column(String(255), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
