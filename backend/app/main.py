"""
TalentX FastAPI application.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.core.config import settings
from app.database import engine, Base

# Import all models so SQLAlchemy registers them
from app.models import *  # noqa: F401, F403

# Import API routers
from app.api import auth, employees, skills, documents, ai, projects, matching, gap, availability, assignments, corrections, dashboard, health  # noqa: F401
from app.admin import page as admin_page  # noqa: F401


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        description="AI-Powered Human Capital Exchange — Discover Hidden Talent",
        version="1.0.0",
        debug=settings.app_debug,
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Health
    app.include_router(health.router)

    # API v1 routes
    app.include_router(auth.router, prefix=settings.api_v1_str)
    app.include_router(employees.router, prefix=settings.api_v1_str)
    app.include_router(skills.router, prefix=settings.api_v1_str)
    app.include_router(documents.router, prefix=settings.api_v1_str)
    app.include_router(ai.router, prefix=settings.api_v1_str)
    app.include_router(projects.router, prefix=settings.api_v1_str)
    app.include_router(matching.router, prefix=settings.api_v1_str)
    app.include_router(gap.router, prefix=settings.api_v1_str)
    app.include_router(availability.router, prefix=settings.api_v1_str)
    app.include_router(assignments.router, prefix=settings.api_v1_str)
    app.include_router(corrections.router, prefix=settings.api_v1_str)
    app.include_router(dashboard.router, prefix=settings.api_v1_str)
    app.include_router(admin_page.router, prefix=settings.api_v1_str)

    # Static file serving for uploads
    upload_dir = settings.upload_dir
    if os.path.isdir(upload_dir):
        app.mount("/uploads", StaticFiles(directory=upload_dir), name="uploads")

    @app.on_event("startup")
    async def startup():
        # Create tables on startup (for dev; use Alembic migrations in production)
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    return app


app = create_app()