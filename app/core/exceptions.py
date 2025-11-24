import logging
from fastapi import Request
from fastapi.responses import JSONResponse
from app.core.schemas import ErrorResponse

logger = logging.getLogger("tms")
logger.setLevel(logging.INFO)

async def http_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled exception: %s", exc)
    return JSONResponse(status_code=500, content=ErrorResponse(message="Internal server error").dict())
