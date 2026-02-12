from fastapi import APIRouter

from app.v1.routes.tasks import router as tasks_router
from app.v1.routes.auth import router as auth_router

api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(tasks_router)
