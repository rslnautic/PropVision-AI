"""Base model class for all ML models."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

import numpy as np
import onnxruntime as ort
import structlog
from PIL import Image

logger = structlog.get_logger()


class BaseModel(ABC):
    """
    Base class for ONNX-based ML models.

    All models use the same preprocessing pipeline:
    1. Resize to 224x224
    2. Normalize to [0, 1]
    3. Apply ImageNet normalization
    """

    IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
    IMAGENET_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)
    INPUT_SIZE = (224, 224)

    def __init__(self, model_path: str | Path, device: str = "cpu"):
        """
        Initialize the model.

        Args:
            model_path: Path to the ONNX model file
            device: Device to run inference on ('cpu' or 'cuda')
        """
        self.model_path = Path(model_path)
        self.device = device
        self._session: ort.InferenceSession | None = None

        if not self.model_path.exists():
            logger.warning("Model file not found", path=str(self.model_path))

    @property
    def session(self) -> ort.InferenceSession:
        """Lazy load the ONNX session."""
        if self._session is None:
            providers = ["CUDAExecutionProvider", "CPUExecutionProvider"]
            if self.device == "cpu":
                providers = ["CPUExecutionProvider"]

            self._session = ort.InferenceSession(
                str(self.model_path),
                providers=providers,
            )
            logger.info(
                "Loaded ONNX model",
                model=self.model_path.name,
                providers=self._session.get_providers(),
            )
        return self._session

    def preprocess(self, image: Image.Image) -> np.ndarray:
        """
        Preprocess an image for model inference.

        Args:
            image: PIL Image in RGB format

        Returns:
            Preprocessed numpy array of shape (1, 3, 224, 224)
        """
        # Resize
        image = image.convert("RGB")
        image = image.resize(self.INPUT_SIZE, Image.Resampling.BILINEAR)

        # Convert to numpy and normalize to [0, 1]
        img_array = np.array(image, dtype=np.float32) / 255.0

        # Apply ImageNet normalization
        img_array = (img_array - self.IMAGENET_MEAN) / self.IMAGENET_STD

        # Transpose to (C, H, W) and add batch dimension
        img_array = img_array.transpose(2, 0, 1)
        img_array = np.expand_dims(img_array, axis=0)

        return img_array

    def run_inference(self, image: Image.Image) -> np.ndarray:
        """
        Run inference on a single image.

        Args:
            image: PIL Image

        Returns:
            Model output as numpy array
        """
        input_tensor = self.preprocess(image)
        input_name = self.session.get_inputs()[0].name
        outputs = self.session.run(None, {input_name: input_tensor})
        return outputs[0]

    @abstractmethod
    def predict(self, image: Image.Image) -> dict[str, Any]:
        """
        Make a prediction on an image.

        Args:
            image: PIL Image

        Returns:
            Prediction results as a dictionary
        """
        pass

    def is_loaded(self) -> bool:
        """Check if the model is loaded and ready."""
        return self.model_path.exists()
