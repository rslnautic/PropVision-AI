"""Room type classifier model."""

from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from src.models.base import BaseModel

# Room type labels
ROOM_TYPES = [
    "living_room",
    "bedroom",
    "master_bedroom",
    "kitchen",
    "bathroom",
    "toilet",
    "dining_room",
    "office",
    "hallway",
    "terrace",
    "balcony",
    "garden",
    "pool",
    "garage",
    "storage",
    "laundry",
    "stairs",
    "exterior_building",
    "exterior_house",
    "view",
    "floorplan",
    "other",
]

ROOM_TYPE_TO_IDX = {name: idx for idx, name in enumerate(ROOM_TYPES)}
IDX_TO_ROOM_TYPE = {idx: name for idx, name in enumerate(ROOM_TYPES)}


class RoomClassifier(BaseModel):
    """
    Classifies the type of room in a property image.

    Uses EfficientNet-B0 backbone with a classification head.
    Output: 22 room type classes.
    """

    def __init__(self, model_path: str | Path | None = None, device: str = "cpu"):
        """Initialize the room classifier."""
        if model_path is None:
            model_path = Path("models/room_classifier.onnx")
        super().__init__(model_path, device)

    def predict(self, image: Image.Image) -> dict[str, Any]:
        """
        Classify the room type in an image.

        Args:
            image: PIL Image

        Returns:
            Dictionary with:
            - primary: Primary room type
            - confidence: Confidence score (0-1)
            - secondary: Secondary room type (if confidence > 0.1)
            - secondary_confidence: Confidence of secondary type
            - all_predictions: List of (room_type, confidence) tuples
        """
        # Run inference
        logits = self.run_inference(image)

        # Apply softmax
        exp_logits = np.exp(logits - np.max(logits))
        probs = exp_logits / exp_logits.sum(axis=1, keepdims=True)
        probs = probs[0]  # Remove batch dimension

        # Get top predictions
        sorted_indices = np.argsort(probs)[::-1]
        primary_idx = sorted_indices[0]
        secondary_idx = sorted_indices[1]

        result = {
            "primary": IDX_TO_ROOM_TYPE[primary_idx],
            "confidence": float(probs[primary_idx]),
            "secondary": None,
            "secondary_confidence": None,
            "all_predictions": [
                {"type": IDX_TO_ROOM_TYPE[idx], "confidence": float(probs[idx])}
                for idx in sorted_indices[:5]
            ],
        }

        # Include secondary if it has meaningful confidence
        if probs[secondary_idx] > 0.1:
            result["secondary"] = IDX_TO_ROOM_TYPE[secondary_idx]
            result["secondary_confidence"] = float(probs[secondary_idx])

        return result
