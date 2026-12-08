"""HTTP API."""

from fastapi import APIRouter

from app.api.routes import debates, health, users

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(debates.router, prefix="/debates", tags=["debates"])
