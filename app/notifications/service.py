# app/notifications/service.py

from sqlalchemy.orm import Session
from datetime import datetime

from app.notifications.models import Notification


# ---------------------------------------------------------
# CREATE NOTIFICATION  (Base function for all modules)
# ---------------------------------------------------------
def create_notification(
    db: Session,
    user_id: int,
    module_name: str,
    event_name: str,
    message: str
) -> Notification:

    notif = Notification(
        user_id=user_id,
        module_name=module_name,
        event_name=event_name,
        message=message
    )

    db.add(notif)
    db.commit()
    db.refresh(notif)
    return notif


# ---------------------------------------------------------
# LIST NOTIFICATIONS (User panel)
# ---------------------------------------------------------
def list_notifications(
    db: Session,
    user_id: int,
    only_unread: bool = False
):
    q = db.query(Notification).filter(Notification.user_id == user_id)

    if only_unread:
        q = q.filter(Notification.is_read == False)

    q = q.order_by(Notification.created_at.desc())

    return q.all()


# ---------------------------------------------------------
# MARK AS READ
# ---------------------------------------------------------
def mark_as_read(db: Session, notification_id: int, user_id: int):

    notif = (
        db.query(Notification)
        .filter(Notification.id == notification_id, Notification.user_id == user_id)
        .first()
    )

    if not notif:
        return None

    notif.is_read = True
    notif.read_at = datetime.utcnow()

    db.add(notif)
    db.commit()
    db.refresh(notif)
    return notif
