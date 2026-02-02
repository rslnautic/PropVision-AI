"""Image analysis endpoints."""

from fastapi import APIRouter, HTTPException, UploadFile

from src.api.schemas.requests import (
    AnalyzeBatchRequest,
    AnalyzeImageRequest,
    AnalyzePropertyRequest,
)
from src.api.schemas.responses import (
    AnalyzeBatchResponse,
    AnalyzeImageResponse,
    AnalyzePropertyResponse,
)

router = APIRouter()


@router.post("/analyze/image", response_model=AnalyzeImageResponse)
async def analyze_image(request: AnalyzeImageRequest) -> AnalyzeImageResponse:
    """
    Analyze a single property image.

    Returns room type, condition score, quality score, and optionally
    detected features and issues.
    """
    # TODO: Implement actual analysis
    # For now, return a mock response
    raise HTTPException(status_code=501, detail="Not implemented yet")


@router.post("/analyze/image/upload", response_model=AnalyzeImageResponse)
async def analyze_image_upload(file: UploadFile) -> AnalyzeImageResponse:
    """
    Analyze an uploaded image file.

    Accepts image files (JPEG, PNG, WebP).
    """
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")

    # TODO: Implement actual analysis
    raise HTTPException(status_code=501, detail="Not implemented yet")


@router.post("/analyze/batch", response_model=AnalyzeBatchResponse)
async def analyze_batch(request: AnalyzeBatchRequest) -> AnalyzeBatchResponse:
    """
    Analyze multiple images asynchronously.

    Returns a batch ID that can be used to retrieve results later.
    Optionally sends results to a webhook URL when complete.
    """
    # TODO: Implement batch processing with Celery
    raise HTTPException(status_code=501, detail="Not implemented yet")


@router.post("/analyze/property", response_model=AnalyzePropertyResponse)
async def analyze_property(request: AnalyzePropertyRequest) -> AnalyzePropertyResponse:
    """
    Analyze all images of a property and return aggregated scores.

    Groups results by room type and calculates overall property scores.
    """
    # TODO: Implement property-level analysis
    raise HTTPException(status_code=501, detail="Not implemented yet")
