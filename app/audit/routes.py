# app/audit/routes.py

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.core.security import verify_token
from app.middleware.rbac import require_permission
from app.audit.service import list_audit_logs as fetch_audit_logs

router = APIRouter()


@router.get("/", dependencies=[Depends(require_permission("audit.view"))])
def get_audit_logs(
    user_id: int | None = Query(None),
    module: str | None = Query(None),
    action: str | None = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),

    db: Session = Depends(get_db),
    token_data: dict = Depends(verify_token)
):

    total, logs = fetch_audit_logs(
        db=db,
        user_id=user_id,
        module_name=module,
        action=action,
        skip=skip,
        limit=limit
    )

    return {
        "total": total,
        "items": logs
    }
