"""Liveness and which providers are configured."""

from fastapi import APIRouter, Depends

from app.api.deps import get_settings
from app.core.config import Settings

router = APIRouter()


@router.get("/health")
def health(settings: Settings = Depends(get_settings)) -> dict[str, str]:
    return {
        "status": "ok",
        "llm_provider": settings.llm_provider,
        "research_provider": settings.research_provider,
    }
