from fastapi import FastAPI

from app.application.errors import ApplicationError
from app.core.config import settings
from app.presentation.api.exception_handlers import (
    application_error_handler,
    unexpected_error_handler,
)
from app.presentation.api.router import api_router

app = FastAPI(
    title=settings.APP_NAME,
    description=settings.APP_DESCRIPTION,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
)

app.add_exception_handler(
    ApplicationError,
    application_error_handler,
)

app.add_exception_handler(
    Exception,
    unexpected_error_handler,
)

app.include_router(
    api_router,
    prefix=settings.API_V1_PREFIX,
)
