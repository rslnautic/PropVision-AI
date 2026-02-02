"""Main property analyzer orchestrator."""

import time
from pathlib import Path
from typing import Any
from uuid import uuid4

import httpx
import structlog
from PIL import Image

from src.api.schemas.requests import AnalyzeOptions
from src.api.schemas.responses import (
    AnalyzeImageResponse,
    ConditionResult,
    DetectedFeature,
    DetectedIssue,
    FeaturesResult,
    ImageMetadata,
    ImageResults,
    IssuesResult,
    QualityResult,
    RoomTypeResult,
)
from src.config import get_settings
from src.models import ConditionScorer, ImageQualityFilter, QualityScorer, RoomClassifier

logger = structlog.get_logger()


class PropertyAnalyzer:
    """
    Main orchestrator for property image analysis.

    Coordinates multiple models to analyze property images:
    1. Image Quality Filter - Discard bad photos
    2. Room Classifier - Identify room type
    3. Condition Scorer - Score physical condition (C1-C6)
    4. Quality Scorer - Score finish quality (Q1-Q6)
    5. Feature Detector - Detect amenities (future)
    6. Issue Detector - Detect problems (future)
    """

    def __init__(self, models_dir: str | Path | None = None, device: str = "cpu"):
        """
        Initialize the analyzer with all required models.

        Args:
            models_dir: Directory containing ONNX model files
            device: Device for inference ('cpu' or 'cuda')
        """
        settings = get_settings()
        self.models_dir = Path(models_dir or settings.models_dir)
        self.device = device

        # Initialize models (lazy loaded)
        self._image_quality: ImageQualityFilter | None = None
        self._room_classifier: RoomClassifier | None = None
        self._condition_scorer: ConditionScorer | None = None
        self._quality_scorer: QualityScorer | None = None

        logger.info("PropertyAnalyzer initialized", models_dir=str(self.models_dir))

    @property
    def image_quality(self) -> ImageQualityFilter:
        """Lazy load image quality filter."""
        if self._image_quality is None:
            self._image_quality = ImageQualityFilter(
                self.models_dir / "image_quality.onnx",
                self.device,
            )
        return self._image_quality

    @property
    def room_classifier(self) -> RoomClassifier:
        """Lazy load room classifier."""
        if self._room_classifier is None:
            self._room_classifier = RoomClassifier(
                self.models_dir / "room_classifier.onnx",
                self.device,
            )
        return self._room_classifier

    @property
    def condition_scorer(self) -> ConditionScorer:
        """Lazy load condition scorer."""
        if self._condition_scorer is None:
            self._condition_scorer = ConditionScorer(
                self.models_dir / "condition_scorer.onnx",
                self.device,
            )
        return self._condition_scorer

    @property
    def quality_scorer(self) -> QualityScorer:
        """Lazy load quality scorer."""
        if self._quality_scorer is None:
            self._quality_scorer = QualityScorer(
                self.models_dir / "quality_scorer.onnx",
                self.device,
            )
        return self._quality_scorer

    async def load_image_from_url(self, url: str) -> Image.Image:
        """Download and load an image from URL."""
        async with httpx.AsyncClient() as client:
            response = await client.get(url, follow_redirects=True)
            response.raise_for_status()
            return Image.open(response.content)

    def load_image_from_base64(self, base64_data: str) -> Image.Image:
        """Load an image from base64 encoded data."""
        import base64
        from io import BytesIO

        # Remove data URL prefix if present
        if "," in base64_data:
            base64_data = base64_data.split(",", 1)[1]

        image_data = base64.b64decode(base64_data)
        return Image.open(BytesIO(image_data))

    def analyze_image(
        self,
        image: Image.Image,
        options: AnalyzeOptions | None = None,
    ) -> AnalyzeImageResponse:
        """
        Analyze a single image.

        Args:
            image: PIL Image to analyze
            options: Analysis options

        Returns:
            AnalyzeImageResponse with results
        """
        start_time = time.time()
        options = options or AnalyzeOptions()

        analysis_id = f"img_{uuid4().hex[:12]}"

        # Get image dimensions
        width, height = image.size

        # Step 1: Check image quality
        quality_result = self.image_quality.predict(image)
        image_quality_score = quality_result["score"]

        # Initialize results
        results = ImageResults()

        # Step 2: Room classification (if requested)
        if options.room_type:
            room_result = self.room_classifier.predict(image)
            results.room_type = RoomTypeResult(
                primary=room_result["primary"],
                confidence=room_result["confidence"],
                secondary=room_result.get("secondary"),
                secondary_confidence=room_result.get("secondary_confidence"),
            )

        # Step 3: Condition scoring (if requested)
        if options.condition_score:
            cond_result = self.condition_scorer.predict(image)
            results.condition = ConditionResult(
                score=cond_result["score"],
                label=cond_result["label"],
                name=cond_result["name"],
                confidence=cond_result["confidence"],
            )

        # Step 4: Quality scoring (if requested)
        if options.quality_score:
            qual_result = self.quality_scorer.predict(image)
            results.quality = QualityResult(
                score=qual_result["score"],
                label=qual_result["label"],
                name=qual_result["name"],
                confidence=qual_result["confidence"],
            )

        # Step 5: Feature detection (if requested) - TODO
        if options.features:
            results.features = FeaturesResult(detected=[])

        # Step 6: Issue detection (if requested) - TODO
        if options.issues:
            results.issues = IssuesResult(detected=[], overall_severity="none")

        # Calculate processing time
        processing_time_ms = int((time.time() - start_time) * 1000)

        return AnalyzeImageResponse(
            id=analysis_id,
            status="completed",
            processing_time_ms=processing_time_ms,
            results=results,
            metadata=ImageMetadata(
                image_quality_score=image_quality_score,
                dimensions={"width": width, "height": height},
            ),
        )

    def is_ready(self) -> bool:
        """Check if all models are loaded and ready."""
        return (
            self.image_quality.is_loaded()
            and self.room_classifier.is_loaded()
            and self.condition_scorer.is_loaded()
            and self.quality_scorer.is_loaded()
        )
