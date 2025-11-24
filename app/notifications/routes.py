from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.security import verify_token
from app.middleware.rbac import require_permission
from app.notifications import service
from app.notifications.models import Notification

router = APIRouter(tags=["Notifications"])


# ---------------------------------------------------------
# LIST NOTIFICATIONS (User Panel)
# ---------------------------------------------------------
@router.get("/", dependencies=[Depends(require_permission("notifications.view"))])
def get_notifications(
    only_unread: bool = False,
    db: Session = Depends(get_db),
    token_data: dict = Depends(verify_token)
):
    user_id = token_data["user_id"]

    items = service.list_notifications(
        db=db,
        user_id=user_id,
        only_unread=only_unread
    )

    return {"items": items, "count": len(items)}


# ---------------------------------------------------------
# MARK SINGLE NOTIFICATION AS READ
# ---------------------------------------------------------
@router.post("/{notification_id}/read",
             dependencies=[Depends(require_permission("notifications.read"))])
def read_notification(
    notification_id: int,
    db: Session = Depends(get_db),
    token_data: dict = Depends(verify_token)
):
    user_id = token_data["user_id"]

    notif = service.mark_as_read(db, notification_id, user_id)
    if not notif:
        raise HTTPException(status_code=404, detail="Notification not found")

    return {"message": "Notification marked as read"}


# ---------------------------------------------------------
# OPTIONAL: MARK ALL NOTIFICATIONS READ
# ---------------------------------------------------------
@router.post("/read-all",
             dependencies=[Depends(require_permission("notifications.read"))])
def read_all_notifications(
    db: Session = Depends(get_db),
    token_data: dict = Depends(verify_token)
):
    user_id = token_data["user_id"]

    items = service.list_notifications(db, user_id, only_unread=True)

    for n in items:
        service.mark_as_read(db, n.id, user_id)

    return {"message": f"{len(items)} notifications marked as read"}
