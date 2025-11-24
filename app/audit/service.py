from sqlalchemy.orm import Session
from datetime import datetime
import json

from app.audit.models import AuditLog


# CREATE AUDIT LOG ENTRY

def log_action(
    db: Session,
    user_id: int | None,
    action: str,
    module_name: str,
    old_value: dict | None = None,
    new_value: dict | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None
) -> AuditLog:

    log = AuditLog(
        user_id=user_id,
        action=action,
        module_name=module_name,
        old_value=json.dumps(old_value) if old_value else None,
        new_value=json.dumps(new_value) if new_value else None,
        ip_address=ip_address,
        user_agent=user_agent,
        created_at=datetime.utcnow()
    )

    db.add(log)
    db.commit()
    db.refresh(log)
    return log


# LIST AUDIT LOGS (ADMIN PANEL)
def list_audit_logs(
    db: Session,
    user_id: int | None = None,
    module_name: str | None = None,
    action: str | None = None,
    skip: int = 0,
    limit: int = 50
):
    q = db.query(AuditLog)

    if user_id:
        q = q.filter(AuditLog.user_id == user_id)

    if module_name:
        q = q.filter(AuditLog.module_name == module_name)

    if action:
        q = q.filter(AuditLog.action == action)

    total = q.count()

    items = (
        q.order_by(AuditLog.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return total, items
