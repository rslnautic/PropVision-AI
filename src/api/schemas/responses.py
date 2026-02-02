"""Response schemas for API endpoints."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


# ============================================================================
# Common types
# ============================================================================


class RoomTypeResult(BaseModel):
    """Room type classification result."""

    primary: str = Field(description="Primary detected room type")
    confidence: float = Field(ge=0, le=1, description="Confidence score")
    secondary: str | None = Field(default=None, description="Secondary room type if ambiguous")
    secondary_confidence: float | None = Field(default=None, ge=0, le=1)


class ConditionResult(BaseModel):
    """Condition score result."""

    score: float = Field(ge=1, le=6, description="Condition score (1.0-6.0)")
    label: str = Field(description="Condition label (C1-C6)")
    name: str = Field(description="Human readable name (Nuevo, Excelente, etc.)")
    confidence: float = Field(ge=0, le=1)


class QualityResult(BaseModel):
    """Quality score result."""

    score: float = Field(ge=1, le=6, description="Quality score (1.0-6.0)")
    label: str = Field(description="Quality label (Q1-Q6)")
    name: str = Field(description="Human readable name (Lujo, Alta, etc.)")
    confidence: float = Field(ge=0, le=1)


class DetectedFeature(BaseModel):
    """Detected feature in an image."""

    code: str = Field(description="Feature code (air_conditioning, parquet, etc.)")
    confidence: float = Field(ge=0, le=1)


class FeaturesResult(BaseModel):
    """Features detection result."""

    detected: list[DetectedFeature] = Field(default_factory=list)


class DetectedIssue(BaseModel):
    """Detected issue in an image."""

    code: str = Field(description="Issue code (humidity_stains, cracks, etc.)")
    severity: Literal["low", "medium", "high", "critical"]
    confidence: float = Field(ge=0, le=1)


class IssuesResult(BaseModel):
    """Issues detection result."""

    detected: list[DetectedIssue] = Field(default_factory=list)
    overall_severity: Literal["none", "low", "medium", "high", "critical"] = "none"


class ImageMetadata(BaseModel):
    """Metadata about the analyzed image."""

    image_quality_score: float = Field(ge=1, le=6)
    dimensions: dict[str, int] | None = None


# ============================================================================
# Single image response
# ============================================================================


class ImageResults(BaseModel):
    """Analysis results for a single image."""

    room_type: RoomTypeResult | None = None
    condition: ConditionResult | None = None
    quality: QualityResult | None = None
    features: FeaturesResult | None = None
    issues: IssuesResult | None = None


class AnalyzeImageResponse(BaseModel):
    """Response schema for single image analysis."""

    id: str = Field(description="Unique analysis ID")
    status: Literal["completed", "failed"] = "completed"
    created_at: datetime = Field(default_factory=datetime.utcnow)
    processing_time_ms: int = Field(description="Processing time in milliseconds")

    results: ImageResults
    metadata: ImageMetadata

    error: str | None = None


# ============================================================================
# Batch response
# ============================================================================


class AnalyzeBatchResponse(BaseModel):
    """Response schema for batch analysis."""

    batch_id: str
    status: Literal["pending", "processing", "completed", "failed"]
    total_images: int
    completed: int = 0
    failed: int = 0
    results_url: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: datetime | None = None

    results: list[AnalyzeImageResponse] | None = None


# ============================================================================
# Property response
# ============================================================================


class RoomBreakdown(BaseModel):
    """Breakdown of scores by room type."""

    condition: float = Field(ge=1, le=6)
    quality: float = Field(ge=1, le=6)
    image_count: int
    features: list[str] = Field(default_factory=list)
    issues: list[str] = Field(default_factory=list)


class PropertySummary(BaseModel):
    """Summary of property-level analysis."""

    overall_condition: ConditionResult
    overall_quality: QualityResult
    key_features: list[str] = Field(default_factory=list)
    key_issues: list[str] = Field(default_factory=list)
    images_analyzed: int
    images_discarded: int


class AnalyzePropertyResponse(BaseModel):
    """Response schema for property-level analysis."""

    property_id: str
    analysis_id: str
    status: Literal["pending", "processing", "completed", "failed"]
    created_at: datetime = Field(default_factory=datetime.utcnow)
    completed_at: datetime | None = None

    summary: PropertySummary | None = None
    room_breakdown: dict[str, RoomBreakdown] | None = None
    individual_results: list[AnalyzeImageResponse] | None = None

    error: str | None = None
