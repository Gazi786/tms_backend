# app/notifications/models.py

from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import declarative_base
from datetime import datetime

Base = declarative_base()

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)

    # Kis user ko notification dikhana hai
    user_id = Column(Integer, nullable=False)

    # Kis module / feature ne notify kiya
    module_name = Column(String(100), nullable=False)      # e.g. "inquiry", "renewal"
    event_name = Column(String(150), nullable=False)       # e.g. "followup_due"

    # Frontend me dikhne wala message
    message = Column(String(255), nullable=False)

    # User ne notification padh liya?
    is_read = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow)
    read_at = Column(DateTime, nullable=True)
