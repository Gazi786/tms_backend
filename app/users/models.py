from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)

    # User Role (1 = Admin, 2 = User, 3 = Manager)
    role_id = Column(Integer, default=2, nullable=False)

    # Password reset security
    last_password_change = Column(DateTime, nullable=True)

    # 🔥 NEW FIELD — Used for Force Logout (invalidate old JWT tokens)
    force_logout_at = Column(DateTime, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
