"""
Health check endpoint.
"""
from fastapi import APIRouter
from app.core.config import settings

router = APIRouter(tags=["health"])


@router.get("/health")
async def health():
    return {
        "status": "ok",
        "app": settings.app_name,
        "env": settings.app_env,
        "ai_mode": "llm" if settings.llm_api_key else "demo",
        "version": "1.0.0",
    }