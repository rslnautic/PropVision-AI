"""PyTorch datasets for real estate images."""

import json
from pathlib import Path
from typing import Callable

import torch
from PIL import Image
from torch.utils.data import Dataset

# Room type mapping from image tags
TAG_TO_ROOM_IDX = {
    "livingRoom": 0,
    "living_room": 0,
    "bedroom": 1,
    "master_bedroom": 2,
    "kitchen": 3,
    "bathroom": 4,
    "toilet": 5,
    "dining_room": 6,
    "office": 7,
    "hallway": 8,
    "terrace": 9,
    "balcony": 10,
    "garden": 11,
    "pool": 12,
    "garage": 13,
    "storage": 14,
    "laundry": 15,
    "stairs": 16,
    "exterior_building": 17,
    "exterior": 17,
    "exterior_house": 18,
    "view": 19,
    "views": 19,
    "floorplan": 20,
    "other": 21,
    "unknown": 21,
}

# Condition mapping
CONDITION_MAPPING = {
    "good": 3.0,  # C3
    "bad": 5.0,   # C5
}

# Quality grade mapping
GRADE_TO_QUALITY = {
    "A": 1.5,
    "B": 2.5,
    "C": 4.0,
    "D": 5.5,
}


class RealEstateDataset(Dataset):
    """
    Generic dataset for real estate images.

    Loads images and metadata from a JSON metadata file.
    """

    def __init__(
        self,
        metadata_path: str | Path,
        images_dir: str | Path,
        transform: Callable | None = None,
    ):
        """
        Initialize the dataset.

        Args:
            metadata_path: Path to JSON metadata file
            images_dir: Base directory for images
            transform: Optional transforms to apply
        """
        self.images_dir = Path(images_dir)
        self.transform = transform

        with open(metadata_path) as f:
            self.metadata = json.load(f)

    def __len__(self) -> int:
        return len(self.metadata)

    def __getitem__(self, idx: int) -> tuple[torch.Tensor, dict]:
        item = self.metadata[idx]
        image_path = self.images_dir / item["image_path"]

        image = Image.open(image_path).convert("RGB")
        if self.transform:
            image = self.transform(image)

        return image, item


class RoomClassificationDataset(Dataset):
    """
    Dataset for room type classification.

    Loads images with room type labels from tags.
    """

    def __init__(
        self,
        metadata_path: str | Path,
        images_dir: str | Path,
        transform: Callable | None = None,
    ):
        self.images_dir = Path(images_dir)
        self.transform = transform

        with open(metadata_path) as f:
            raw_metadata = json.load(f)

        # Filter to only items with valid room types
        self.metadata = []
        for item in raw_metadata:
            room_type = item.get("room_type", "unknown")
            if room_type in TAG_TO_ROOM_IDX:
                self.metadata.append(item)

    def __len__(self) -> int:
        return len(self.metadata)

    def __getitem__(self, idx: int) -> tuple[torch.Tensor, int]:
        item = self.metadata[idx]
        image_path = self.images_dir / item["image_path"]

        image = Image.open(image_path).convert("RGB")
        if self.transform:
            image = self.transform(image)

        room_type = item.get("room_type", "unknown")
        label = TAG_TO_ROOM_IDX.get(room_type, 21)  # Default to "other"

        return image, label


class ConditionScoringDataset(Dataset):
    """
    Dataset for condition scoring.

    Loads images with condition labels.
    """

    def __init__(
        self,
        metadata_path: str | Path,
        images_dir: str | Path,
        transform: Callable | None = None,
    ):
        self.images_dir = Path(images_dir)
        self.transform = transform

        with open(metadata_path) as f:
            raw_metadata = json.load(f)

        # Filter to only items with condition labels
        self.metadata = []
        for item in raw_metadata:
            if item.get("vision_condition") in CONDITION_MAPPING:
                self.metadata.append(item)
            elif item.get("condition_score") is not None:
                self.metadata.append(item)

    def __len__(self) -> int:
        return len(self.metadata)

    def __getitem__(self, idx: int) -> tuple[torch.Tensor, float]:
        item = self.metadata[idx]
        image_path = self.images_dir / item["image_path"]

        image = Image.open(image_path).convert("RGB")
        if self.transform:
            image = self.transform(image)

        # Get condition score
        if "condition_score" in item and item["condition_score"] is not None:
            score = float(item["condition_score"])
        else:
            condition = item.get("vision_condition", "good")
            score = CONDITION_MAPPING.get(condition, 3.5)

        return image, torch.tensor(score, dtype=torch.float32)


class QualityScoringDataset(Dataset):
    """
    Dataset for quality scoring.

    Loads images with quality grade labels.
    """

    def __init__(
        self,
        metadata_path: str | Path,
        images_dir: str | Path,
        transform: Callable | None = None,
    ):
        self.images_dir = Path(images_dir)
        self.transform = transform

        with open(metadata_path) as f:
            raw_metadata = json.load(f)

        # Filter to only items with quality labels
        self.metadata = []
        for item in raw_metadata:
            if item.get("quality_grade") in GRADE_TO_QUALITY:
                self.metadata.append(item)
            elif item.get("quality_score") is not None:
                self.metadata.append(item)

    def __len__(self) -> int:
        return len(self.metadata)

    def __getitem__(self, idx: int) -> tuple[torch.Tensor, float]:
        item = self.metadata[idx]
        image_path = self.images_dir / item["image_path"]

        image = Image.open(image_path).convert("RGB")
        if self.transform:
            image = self.transform(image)

        # Get quality score
        if "quality_score" in item and item["quality_score"] is not None:
            score = float(item["quality_score"])
        else:
            grade = item.get("quality_grade", "C")
            score = GRADE_TO_QUALITY.get(grade, 3.5)

        return image, torch.tensor(score, dtype=torch.float32)
