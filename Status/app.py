"""FastAPI application setup and configuration.

This module initializes the FastAPI application with all middleware,
routes, and static file serving configured.
"""

import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .config import get_settings
from .logging_config import setup_logging
from .views import router

# Application state
_start_time: float = 0.0


class HealthResponse(BaseModel):
    """Health check response model."""

    status: str = Field(..., description="Service status", examples=["healthy"])
    version: str = Field(..., description="Application version", examples=["0.1.0"])
    uptime: float = Field(..., description="Application uptime in seconds", examples=[3600.5])


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan handler for startup and shutdown events."""
    global _start_time
    
    # Startup
    settings = get_settings()
    logger = setup_logging(settings.log_level)
    logger.info("Starting %s v%s", settings.app_name, settings.app_version)
    _start_time = time.time()
    
    yield
    
    # Shutdown
    logger.info("Shutting down %s", settings.app_name)


def create_app() -> FastAPI:
    """Create and configure the FastAPI application.
    
    Returns:
        Configured FastAPI application instance.
    """
    settings = get_settings()
    
    app = FastAPI(
        title=settings.app_name,
        description=settings.app_description,
        version=settings.app_version,
        lifespan=lifespan,
        redirect_slashes=True,
    )
    
    # Configure CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=settings.cors_allow_credentials,
        allow_methods=settings.cors_allow_methods,
        allow_headers=settings.cors_allow_headers,
    )
    
    # Include API routes
    app.include_router(router, prefix="/api")
    
    # Mount static files
    static_dir = Path(__file__).parent.parent / "static"
    if static_dir.exists():
        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
    
    # Register root and health endpoints
    @app.get("/", include_in_schema=False)
    async def root() -> FileResponse:
        """Serve the dashboard UI."""
        index_path = static_dir / "index.html"
        if index_path.exists():
            return FileResponse(str(index_path))
        return FileResponse(str(static_dir / "index.html"))
    
    @app.get(
        "/health",
        response_model=HealthResponse,
        tags=["Health"],
        summary="Health check",
        description="Returns service health status, version, and uptime.",
    )
    async def health_check() -> HealthResponse:
        """Health check endpoint for monitoring and orchestration."""
        return HealthResponse(
            status="healthy",
            version=settings.app_version,
            uptime=time.time() - _start_time if _start_time else 0.0,
        )
    
    return app


# Create the application instance
app = create_app()
