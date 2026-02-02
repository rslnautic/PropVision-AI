# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Real Estate Vision AI is an open-source property image analysis system using computer vision. It provides condition scoring (Fannie Mae C1-C6 standard), quality scoring (Q1-Q6), room classification, damage detection, and feature extraction from property photos. Primary focus is the Spanish/European market.

## Tech Stack

- **API**: FastAPI with async support
- **ML Framework**: PyTorch + HuggingFace Transformers, PyTorch Lightning for training
- **Inference**: ONNX Runtime (CPU/GPU)
- **Vision LLM**: Ollama with qwen3-vl:8b for weak labeling
- **Database**: PostgreSQL (existing madrid_rooms DB with ~217k property images)
- **Experiment Tracking**: Weights & Biases
- **Dataset Management**: DVC

## Build & Run Commands

```bash
# Install dependencies
pip install -e ".[dev]"

# Download pre-trained models
python scripts/download_models.py

# Start API server
uvicorn src.api.main:app --reload

# Run tests
pytest tests/
pytest tests/test_api.py  # single test file
```

## Training Pipeline

```bash
# Download images from postgres DB
python scripts/download_images.py --table rooms --limit 1000

# Weak labeling with Claude
python labeling/weak_labeler.py --model claude --batch-size 100

# Train condition model
python training/scripts/train_condition.py --config training/configs/condition.yaml

# Export to ONNX
python training/scripts/export_onnx.py --model condition
```

## Architecture

```
src/
├── api/           # FastAPI endpoints (analyze, condition, quality, batch)
├── models/        # ML model wrappers (ConditionScorer, QualityScorer, RoomClassifier, DamageDetector, FeatureExtractor)
├── inference/     # ONNX Runtime engine and preprocessing
└── utils/         # Image utilities and config

training/
├── datasets/      # PyTorch datasets and augmentations
├── scripts/       # Training and export scripts
└── configs/       # YAML configs per model

labeling/
├── weak_labeler.py   # LLM-assisted labeling with Claude
└── scraper.py        # Image collection from portals
```

## Data Source

PostgreSQL database `madrid_rooms` contains:
- `rooms` table: ~7k properties, ~70k images with `images` JSONB field
- `apartments` table: ~9.8k properties, ~147k images

Images are stored as JSONB arrays with URLs and tags (livingRoom, bedroom, kitchen, bathroom, etc.).

Existing labels: `vision_condition` (good/bad), `quality_grade` (A-D), detailed scoring columns on apartments (walls, bathroom, kitchen, floors 1-5 scale).

## Environment Variables

Copy `.env.example` to `.env`. Key variables:
- `DATABASE_URL`: PostgreSQL connection for madrid_rooms
- `OLLAMA_HOST` / `OLLAMA_VISION_MODEL`: Local vision LLM (qwen3-vl:8b)
- `ANTHROPIC_API_KEY`: For weak labeling pipeline
- `WANDB_API_KEY`: Experiment tracking

## Scoring Standards

**Condition (C1-C6)**: Fannie Mae standard - C1 (Brand New) to C6 (Poor/needs renovation)

**Quality (Q1-Q6)**: Q1 (Luxury) to Q6 (Minimal finishes)

Map existing DB labels: `good` → C3, `bad` → C5; apartments with detailed 1-5 scores can be averaged and mapped to C2-C6.

## Model Architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for detailed model specifications.

**Pipeline**: Image Quality Filter → Room Classifier → Condition/Quality Regression → Aggregation

**Models** (all EfficientNet-B0 backbone):
- Room Classifier (classification, 15 classes)
- Image Quality Filter (regression 1-6, discards bad photos)
- Condition Scorer (regression 1-6, Fannie Mae C-scale)
- Quality Scorer (regression 1-6, finish quality)
