# app/audit/decorator.py

from functools import wraps
from fastapi import Request, HTTPException
from sqlalchemy.orm import Session
import json

from app.core.db import get_db
from app.audit.service import log_action


def audit(action: str, module: str):
    """
    Decorator for automatic audit logging.
    Usage:
        @audit("users.update", module="users")
    """
    def decorator(func):

        @wraps(func)
        async def wrapper(*args, **kwargs):

            # -------------------------------------------------------
            # GET REQUEST OBJECT
            # -------------------------------------------------------
            request: Request = kwargs.get("request")

            if not request:
                for a in args:
                    if isinstance(a, Request):
                        request = a
                        break

            if not request:
                raise HTTPException(status_code=500, detail="Request object missing in audit decorator")


            # -------------------------------------------------------
            # GET DB SESSION
            # -------------------------------------------------------
            db: Session = kwargs.get("db")
            if not db:
                # use dependency manually
                try:
                    db = next(get_db())
                except:
                    raise HTTPException(status_code=500, detail="DB session not available")


            # -------------------------------------------------------
            # GET TOKEN DATA (user_id)
            # -------------------------------------------------------
            token_data = kwargs.get("token_data")
            user_id = None

            if token_data:
                # Many JWT payloads use 'sub'
                user_id = token_data.get("user_id") or token_data.get("sub")

                # Convert string → int
                try:
                    if isinstance(user_id, str):
                        user_id = int(user_id)
                except:
                    pass


            # -------------------------------------------------------
            # CLIENT META DATA
            # -------------------------------------------------------
            ip_address = request.client.host if request.client else None
            user_agent = request.headers.get("User-Agent")


            # -------------------------------------------------------
            # GET REQUEST BODY SAFELY
            # -------------------------------------------------------
            old_data = None
            try:
                body_bytes = await request.body()
                if body_bytes:
                    old_data = json.loads(body_bytes.decode())

                # reset stream for FastAPI (VERY IMPORTANT)
                request._receive = lambda: {"type": "http.request", "body": body_bytes}
            except:
                old_data = None


            # -------------------------------------------------------
            # CALL ACTUAL ROUTE FUNCTION
            # -------------------------------------------------------
            response = await func(*args, **kwargs)


            # -------------------------------------------------------
            # FORMAT NEW DATA
            # -------------------------------------------------------
            new_data = None
            try:
                if isinstance(response, dict):
                    new_data = response
                else:
                    # Convert Pydantic / ORM into dict
                    new_data = json.loads(json.dumps(response, default=str))
            except:
                new_data = None


            # -------------------------------------------------------
            # WRITE AUDIT LOG
            # -------------------------------------------------------
            try:
                log_action(
                    db=db,
                    user_id=user_id,
                    action=action,
                    module_name=module,
                    old_value=old_data,
                    new_value=new_data,
                    ip_address=ip_address,
                    user_agent=user_agent
                )
            except Exception as e:
                print("⚠️ Audit log failed:", e)


            return response

        return wrapper
    return decorator
