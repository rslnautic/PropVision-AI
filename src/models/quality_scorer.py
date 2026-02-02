"""Quality score model (Q1-Q6)."""

from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from src.models.base import BaseModel

# Quality labels
QUALITY_LABELS = {
    1: ("Q1", "Lujo"),
    2: ("Q2", "Alta"),
    3: ("Q3", "Media-Alta"),
    4: ("Q4", "Media"),
    5: ("Q5", "Media-Baja"),
    6: ("Q6", "Baja"),
}


def score_to_label(score: float) -> tuple[str, str]:
    """Convert a float score to (label, name)."""
    rounded = max(1, min(6, round(score)))
    return QUALITY_LABELS[rounded]


class QualityScorer(BaseModel):
    """
    Scores the finish quality of a property from an image.

    Uses EfficientNet-B0 backbone with a regression head.
    Output: Score from 1.0 (best) to 6.0 (worst).

    Quality scale:
    - Q1: Luxury / Lujo
    - Q2: High / Alta
    - Q3: Medium-High / Media-Alta
    - Q4: Medium / Media
    - Q5: Medium-Low / Media-Baja
    - Q6: Low / Baja
    """

    def __init__(self, model_path: str | Path | None = None, device: str = "cpu"):
        """Initialize the quality scorer."""
        if model_path is None:
            model_path = Path("models/quality_scorer.onnx")
        super().__init__(model_path, device)

    def predict(self, image: Image.Image) -> dict[str, Any]:
        """
        Score the quality of a property image.

        Args:
            image: PIL Image

        Returns:
            Dictionary with:
            - score: Float score from 1.0 to 6.0
            - label: Quality label (Q1-Q6)
            - name: Human readable name
            - confidence: Confidence estimate
        """
        # Run inference
        output = self.run_inference(image)

        # Model outputs sigmoid(x) in range [0, 1], scale to [1, 6]
        raw_score = float(output[0, 0])
        score = raw_score * 5.0 + 1.0
        score = max(1.0, min(6.0, score))

        # Get label
        label, name = score_to_label(score)

        # Estimate confidence
        decimal_part = score - int(score)
        confidence = 1.0 - 2.0 * abs(decimal_part - 0.5)
        confidence = max(0.5, min(1.0, confidence))

        return {
            "score": round(score, 2),
            "label": label,
            "name": name,
            "confidence": round(confidence, 2),
        }
