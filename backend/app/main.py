"""FastAPI application factory.

Run from the backend folder:
    uvicorn app.main:app --reload

Swagger:  http://localhost:8000/docs
"""

from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.exceptions import register_exception_handlers
from app.routers import catalog, health, ollama, rank


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "Explainable ranking of local (Ollama) and cloud LLMs "
            "by privacy, RAM, context, and monthly cost."
        ),
    )

    app.state.debug = settings.debug

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)

    app.include_router(health.router)
    app.include_router(catalog.router)
    app.include_router(ollama.router)
    app.include_router(rank.router)

    return app


app = create_app()