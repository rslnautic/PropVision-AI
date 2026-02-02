"""Results retrieval endpoints."""

from fastapi import APIRouter, HTTPException

from src.api.schemas.responses import AnalyzeBatchResponse

router = APIRouter()


@router.get("/results/{job_id}")
async def get_results(job_id: str) -> AnalyzeBatchResponse:
    """
    Get results for an async job (batch or property analysis).

    Returns the current status and results if complete.
    """
    # TODO: Implement results retrieval from Redis/database
    raise HTTPException(status_code=501, detail="Not implemented yet")
