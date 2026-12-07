import logging

from fastapi import Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from app.application.errors import (
    InvalidPhoneNumberError,
    ResourceConflictError,
    ResourceNotFoundError,
    TrackingCodeGenerationError,
)

logger = logging.getLogger(__name__)


async def application_error_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    if isinstance(exc, InvalidPhoneNumberError):
        status_code = 422
        message = "Invalid phone number."

    elif isinstance(exc, ResourceNotFoundError):
        status_code = 404
        message = "Resource not found."

    elif isinstance(exc, ResourceConflictError):
        status_code = 409
        message = "Resource conflict."

    elif isinstance(exc, TrackingCodeGenerationError):
        status_code = 503
        message = "Could not register the request right now. Please try again."

    else:
        status_code = 400
        message = "Application error."

    return JSONResponse(
        status_code=status_code,
        content={"detail": message},
    )


async def database_error_handler(
    request: Request,
    exc: SQLAlchemyError,
) -> JSONResponse:
    logger.exception("Database operation failed", exc_info=exc)
    return JSONResponse(
        status_code=503,
        content={"detail": "Database service is temporarily unavailable."},
    )


async def unexpected_error_handler(
    request: Request,
    exc: Exception,
) -> JSONResponse:
    logger.exception(
        "Unexpected application error",
        exc_info=exc,
    )

    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error."},
    )
