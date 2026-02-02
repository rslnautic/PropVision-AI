"""Regression models for scoring."""

import pytorch_lightning as pl
import torch
import torch.nn as nn
from torchmetrics import MeanAbsoluteError, MeanSquaredError

from training.models.backbone import EfficientNetBackbone


class ConditionScorerModel(pl.LightningModule):
    """
    Condition score regressor using EfficientNet-B0 backbone.

    Input: 224x224 RGB image
    Output: Score from 1.0 to 6.0 (C1-C6)
    """

    def __init__(
        self,
        learning_rate: float = 1e-4,
        pretrained: bool = True,
    ):
        super().__init__()
        self.save_hyperparameters()

        self.backbone = EfficientNetBackbone(pretrained=pretrained)
        self.regressor = nn.Sequential(
            nn.Dropout(0.2),
            nn.Linear(self.backbone.feature_dim, 256),
            nn.ReLU(),
            nn.Linear(256, 1),
            nn.Sigmoid(),  # Output [0, 1]
        )

        # Metrics
        self.train_mae = MeanAbsoluteError()
        self.val_mae = MeanAbsoluteError()
        self.val_mse = MeanSquaredError()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        features = self.backbone(x)
        score = self.regressor(features)
        # Scale from [0, 1] to [1, 6]
        return score * 5.0 + 1.0

    def training_step(self, batch: tuple, batch_idx: int) -> torch.Tensor:
        images, labels = batch
        preds = self(images).squeeze()
        loss = nn.functional.mse_loss(preds, labels)

        self.train_mae(preds, labels)

        self.log("train/loss", loss, prog_bar=True)
        self.log("train/mae", self.train_mae, prog_bar=True)

        return loss

    def validation_step(self, batch: tuple, batch_idx: int) -> None:
        images, labels = batch
        preds = self(images).squeeze()
        loss = nn.functional.mse_loss(preds, labels)

        self.val_mae(preds, labels)
        self.val_mse(preds, labels)

        self.log("val/loss", loss, prog_bar=True)
        self.log("val/mae", self.val_mae, prog_bar=True)
        self.log("val/mse", self.val_mse)

    def configure_optimizers(self):
        optimizer = torch.optim.AdamW(self.parameters(), lr=self.hparams.learning_rate)
        scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
            optimizer, T_max=10, eta_min=1e-6
        )
        return {"optimizer": optimizer, "lr_scheduler": scheduler}


class QualityScorerModel(pl.LightningModule):
    """
    Quality score regressor using EfficientNet-B0 backbone.

    Input: 224x224 RGB image
    Output: Score from 1.0 to 6.0 (Q1-Q6)
    """

    def __init__(
        self,
        learning_rate: float = 1e-4,
        pretrained: bool = True,
    ):
        super().__init__()
        self.save_hyperparameters()

        self.backbone = EfficientNetBackbone(pretrained=pretrained)
        self.regressor = nn.Sequential(
            nn.Dropout(0.2),
            nn.Linear(self.backbone.feature_dim, 256),
            nn.ReLU(),
            nn.Linear(256, 1),
            nn.Sigmoid(),
        )

        # Metrics
        self.train_mae = MeanAbsoluteError()
        self.val_mae = MeanAbsoluteError()
        self.val_mse = MeanSquaredError()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        features = self.backbone(x)
        score = self.regressor(features)
        return score * 5.0 + 1.0

    def training_step(self, batch: tuple, batch_idx: int) -> torch.Tensor:
        images, labels = batch
        preds = self(images).squeeze()
        loss = nn.functional.mse_loss(preds, labels)

        self.train_mae(preds, labels)

        self.log("train/loss", loss, prog_bar=True)
        self.log("train/mae", self.train_mae, prog_bar=True)

        return loss

    def validation_step(self, batch: tuple, batch_idx: int) -> None:
        images, labels = batch
        preds = self(images).squeeze()
        loss = nn.functional.mse_loss(preds, labels)

        self.val_mae(preds, labels)
        self.val_mse(preds, labels)

        self.log("val/loss", loss, prog_bar=True)
        self.log("val/mae", self.val_mae, prog_bar=True)
        self.log("val/mse", self.val_mse)

    def configure_optimizers(self):
        optimizer = torch.optim.AdamW(self.parameters(), lr=self.hparams.learning_rate)
        scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
            optimizer, T_max=10, eta_min=1e-6
        )
        return {"optimizer": optimizer, "lr_scheduler": scheduler}
