"""FastAPI application entry point."""

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.routes import analyze, health, results
from src.config import get_settings

logger = structlog.get_logger()


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title="Real Estate Vision AI",
        description="Property image analysis API",
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(health.router, tags=["Health"])
    app.include_router(analyze.router, prefix=settings.api_prefix, tags=["Analyze"])
    app.include_router(results.router, prefix=settings.api_prefix, tags=["Results"])

    @app.on_event("startup")
    async def startup_event() -> None:
        logger.info("Starting Real Estate Vision AI API", version="0.1.0")

    @app.on_event("shutdown")
    async def shutdown_event() -> None:
        logger.info("Shutting down Real Estate Vision AI API")

    return app


app = create_app()


def run() -> None:
    """Run the application with uvicorn."""
    import uvicorn

    settings = get_settings()
    uvicorn.run(
        "src.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
    )


if __name__ == "__main__":
    run()
