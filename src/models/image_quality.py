"""Image quality filter model."""

from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from src.models.base import BaseModel


class ImageQualityFilter(BaseModel):
    """
    Scores the technical quality of an image (not the property condition).

    Used to filter out:
    - Blurry images
    - Poorly lit images
    - Extreme close-ups
    - Bad angles
    - Low resolution
    - Screenshots / renders

    Uses EfficientNet-B0 backbone with a regression head.
    Output: Score from 1.0 (best) to 6.0 (worst).

    Images with score >= 3.0 should be discarded.
    """

    def __init__(self, model_path: str | Path | None = None, device: str = "cpu"):
        """Initialize the image quality filter."""
        if model_path is None:
            model_path = Path("models/image_quality.onnx")
        super().__init__(model_path, device)

    def predict(self, image: Image.Image) -> dict[str, Any]:
        """
        Score the technical quality of an image.

        Args:
            image: PIL Image

        Returns:
            Dictionary with:
            - score: Float score from 1.0 (excellent) to 6.0 (unusable)
            - is_acceptable: Boolean indicating if image should be used
            - recommendation: String recommendation (use, review, discard)
        """
        # Run inference
        output = self.run_inference(image)

        # Model outputs sigmoid(x) in range [0, 1], scale to [1, 6]
        raw_score = float(output[0, 0])
        score = raw_score * 5.0 + 1.0
        score = max(1.0, min(6.0, score))

        # Determine recommendation
        if score < 3.0:
            recommendation = "use"
            is_acceptable = True
        elif score < 4.0:
            recommendation = "review"
            is_acceptable = True
        else:
            recommendation = "discard"
            is_acceptable = False

        return {
            "score": round(score, 2),
            "is_acceptable": is_acceptable,
            "recommendation": recommendation,
        }

    def should_discard(self, image: Image.Image, threshold: float = 3.0) -> bool:
        """
        Quick check if an image should be discarded.

        Args:
            image: PIL Image
            threshold: Score threshold for discarding (default 3.0)

        Returns:
            True if image should be discarded
        """
        result = self.predict(image)
        return result["score"] >= threshold
