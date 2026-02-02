"""Schema validation tests."""

import pytest
from pydantic import ValidationError

from src.api.schemas.requests import (
    AnalyzeBatchRequest,
    AnalyzeImageRequest,
    AnalyzeOptions,
    BatchImageSource,
    ImageSource,
)


def test_image_source_requires_url_or_base64() -> None:
    """Test that ImageSource requires at least one source."""
    with pytest.raises(ValidationError):
        ImageSource()


def test_image_source_with_url() -> None:
    """Test ImageSource with URL."""
    source = ImageSource(url="https://example.com/image.jpg")
    assert source.url is not None
    assert source.base64 is None


def test_image_source_with_base64() -> None:
    """Test ImageSource with base64."""
    source = ImageSource(base64="data:image/png;base64,ABC123")
    assert source.url is None
    assert source.base64 is not None


def test_analyze_options_defaults() -> None:
    """Test AnalyzeOptions default values."""
    options = AnalyzeOptions()
    assert options.room_type is True
    assert options.condition_score is True
    assert options.quality_score is True
    assert options.features is False
    assert options.issues is False


def test_analyze_image_request() -> None:
    """Test AnalyzeImageRequest validation."""
    request = AnalyzeImageRequest(
        image=ImageSource(url="https://example.com/image.jpg"),
        options=AnalyzeOptions(features=True),
    )
    assert request.image.url is not None
    assert request.options.features is True


def test_analyze_batch_request_max_images() -> None:
    """Test batch request respects image limit."""
    images = [BatchImageSource(url=f"https://example.com/{i}.jpg") for i in range(101)]
    with pytest.raises(ValidationError):
        AnalyzeBatchRequest(images=images)


def test_analyze_batch_request_min_images() -> None:
    """Test batch request requires at least one image."""
    with pytest.raises(ValidationError):
        AnalyzeBatchRequest(images=[])
