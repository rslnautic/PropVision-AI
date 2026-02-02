"""Request schemas for API endpoints."""

from typing import Literal

from pydantic import BaseModel, Field, HttpUrl


class ImageSource(BaseModel):
    """Image source - either URL or base64 encoded."""

    url: HttpUrl | None = None
    base64: str | None = None

    def model_post_init(self, __context: object) -> None:
        """Validate that at least one source is provided."""
        if not self.url and not self.base64:
            raise ValueError("Either 'url' or 'base64' must be provided")


class AnalyzeOptions(BaseModel):
    """Options for image analysis."""

    room_type: bool = Field(default=True, description="Detect room type")
    condition_score: bool = Field(default=True, description="Calculate condition score (C1-C6)")
    quality_score: bool = Field(default=True, description="Calculate quality score (Q1-Q6)")
    features: bool = Field(default=False, description="Detect features (pool, terrace, etc.)")
    issues: bool = Field(default=False, description="Detect issues (humidity, cracks, etc.)")


class AnalyzeImageRequest(BaseModel):
    """Request schema for single image analysis."""

    image: ImageSource
    options: AnalyzeOptions = Field(default_factory=AnalyzeOptions)


class BatchImageSource(BaseModel):
    """Image source for batch processing with optional hint."""

    url: HttpUrl | None = None
    base64: str | None = None
    hint: str | None = Field(
        default=None,
        description="Optional room type hint (living_room, kitchen, etc.)",
    )


class AnalyzeBatchRequest(BaseModel):
    """Request schema for batch image analysis."""

    images: list[BatchImageSource] = Field(min_length=1, max_length=100)
    options: AnalyzeOptions = Field(default_factory=AnalyzeOptions)
    webhook_url: HttpUrl | None = Field(
        default=None,
        description="URL to receive results when processing is complete",
    )


class AnalyzePropertyRequest(BaseModel):
    """Request schema for property-level analysis."""

    property_id: str = Field(description="External property identifier")
    images: list[BatchImageSource] = Field(min_length=1, max_length=50)
    property_type: Literal["apartment", "house", "studio", "penthouse", "villa"] = Field(
        default="apartment"
    )
    options: AnalyzeOptions = Field(default_factory=AnalyzeOptions)
    webhook_url: HttpUrl | None = None
