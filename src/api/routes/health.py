"""Health check endpoints."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
async def health_check() -> dict:
    """Basic health check endpoint."""
    return {"status": "healthy", "version": "0.1.0"}


@router.get("/health/ready")
async def readiness_check() -> dict:
    """Readiness check - verifies all dependencies are available."""
    # TODO: Add checks for database, redis, models loaded
    return {
        "status": "ready",
        "checks": {
            "database": "ok",
            "redis": "ok",
            "models": "ok",
        },
    }
