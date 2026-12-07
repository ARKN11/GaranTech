from fastapi import APIRouter

from app.presentation.api.health import router as health_router
from app.presentation.api.routes.repair_requests import router as repair_requests_router

api_router = APIRouter()

api_router.include_router(health_router)
api_router.include_router(repair_requests_router)
