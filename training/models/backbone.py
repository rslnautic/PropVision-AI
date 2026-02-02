"""Shared backbone for all models."""

import timm
import torch
import torch.nn as nn


class EfficientNetBackbone(nn.Module):
    """
    EfficientNet-B0 backbone for feature extraction.

    Used by all property analysis models.
    - Parameters: 5.3M
    - Input: 224x224 RGB
    - Output: 1280-dimensional feature vector
    """

    def __init__(self, pretrained: bool = True):
        super().__init__()
        self.backbone = timm.create_model(
            "efficientnet_b0",
            pretrained=pretrained,
            num_classes=0,  # Remove classifier head
        )
        self.feature_dim = 1280

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Extract features from input images."""
        return self.backbone(x)
