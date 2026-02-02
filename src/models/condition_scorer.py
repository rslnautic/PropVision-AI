"""Condition score model (C1-C6)."""

from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from src.models.base import BaseModel

# Condition labels
CONDITION_LABELS = {
    1: ("C1", "Nuevo/Impecable"),
    2: ("C2", "Excelente"),
    3: ("C3", "Bueno"),
    4: ("C4", "Regular"),
    5: ("C5", "Necesita reforma"),
    6: ("C6", "Ruinoso"),
}


def score_to_label(score: float) -> tuple[str, str]:
    """Convert a float score to (label, name)."""
    rounded = max(1, min(6, round(score)))
    return CONDITION_LABELS[rounded]


class ConditionScorer(BaseModel):
    """
    Scores the physical condition of a property from an image.

    Uses EfficientNet-B0 backbone with a regression head.
    Output: Score from 1.0 (best) to 6.0 (worst).

    Based on Fannie Mae UAD condition ratings:
    - C1: Brand New / Impecable
    - C2: Like New / Excelente
    - C3: Good / Bueno
    - C4: Average / Regular
    - C5: Fair / Necesita reforma
    - C6: Poor / Ruinoso
    """

    def __init__(self, model_path: str | Path | None = None, device: str = "cpu"):
        """Initialize the condition scorer."""
        if model_path is None:
            model_path = Path("models/condition_scorer.onnx")
        super().__init__(model_path, device)

    def predict(self, image: Image.Image) -> dict[str, Any]:
        """
        Score the condition of a property image.

        Args:
            image: PIL Image

        Returns:
            Dictionary with:
            - score: Float score from 1.0 to 6.0
            - label: Condition label (C1-C6)
            - name: Human readable name
            - confidence: Confidence estimate (based on distance from decision boundary)
        """
        # Run inference
        output = self.run_inference(image)

        # Model outputs sigmoid(x) in range [0, 1], scale to [1, 6]
        raw_score = float(output[0, 0])
        score = raw_score * 5.0 + 1.0
        score = max(1.0, min(6.0, score))

        # Get label
        label, name = score_to_label(score)

        # Estimate confidence based on distance from decision boundaries
        # Higher confidence when further from .5 boundaries
        decimal_part = score - int(score)
        confidence = 1.0 - 2.0 * abs(decimal_part - 0.5)
        confidence = max(0.5, min(1.0, confidence))

        return {
            "score": round(score, 2),
            "label": label,
            "name": name,
            "confidence": round(confidence, 2),
        }
