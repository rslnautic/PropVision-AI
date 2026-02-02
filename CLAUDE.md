# CLAUDE.md

This file provides guidance to Claude Code when working with this repository.

## Project Overview

PropVision AI is an open-source property image analysis system using computer vision. It provides:
- **Room Classification**: 22 room types
- **Condition Scoring**: C1-C6 (Fannie Mae standard, adapted for Spanish market)
- **Quality Scoring**: Q1-Q6 (finish quality)
- **Feature Detection**: 36 detectable features (pool, terrace, parquet, etc.)
- **Issue Detection**: 15 detectable problems (humidity, cracks, etc.)

Primary focus is the Spanish/European market.

## Tech Stack

- **API**: FastAPI with async support
- **ML Framework**: PyTorch + timm + PyTorch Lightning
- **Inference**: ONNX Runtime (CPU/GPU)
- **Database**: PostgreSQL (existing madrid_rooms DB with ~217k property images)
- **Experiment Tracking**: Weights & Biases
- **Dataset Management**: DVC
- **Weak Labeling**: Claude API (future, for dataset expansion)

## Build & Run Commands

```bash
# Install dependencies
pip install -e ".[dev]"

# Start API server
uvicorn src.api.main:app --reload

# Run tests
pytest tests/
pytest tests/test_api.py -v  # single test file

# Type checking
mypy src/

# Linting
ruff check src/
ruff format src/
```

## Training Pipeline

```bash
# Download images from postgres DB
python scripts/download_images.py --table rooms --limit 5000

# Train models
python training/scripts/train_room.py --config training/configs/room.yaml
python training/scripts/train_condition.py --config training/configs/condition.yaml
python training/scripts/train_quality.py --config training/configs/quality.yaml

# Export to ONNX
python training/scripts/export_onnx.py --model room --checkpoint best.ckpt
```

## Architecture

```
src/
├── api/           # FastAPI endpoints
│   ├── routes/    # /v1/analyze/image, /v1/analyze/batch, /v1/analyze/property
│   └── schemas/   # Pydantic request/response models
├── core/          # Business logic
│   ├── analyzer.py      # Main orchestrator
│   ├── preprocessor.py  # Image preprocessing
│   └── aggregator.py    # Property-level aggregation
├── models/        # ML model wrappers
│   ├── room_classifier.py
│   ├── condition_scorer.py
│   ├── quality_scorer.py
│   ├── image_quality.py
│   ├── feature_detector.py
│   └── issue_detector.py
├── inference/     # ONNX Runtime engine
└── storage/       # Database, cache, object storage

training/
├── datasets/      # PyTorch datasets
├── models/        # Model definitions (EfficientNet-B0 based)
├── scripts/       # Training and export scripts
└── configs/       # YAML configs per model
```

## Model Architecture

All models use **EfficientNet-B0** backbone (5.3M params, 224x224 input):
- **RoomClassifier**: Classification head (22 classes)
- **ConditionScorer**: Regression head (1-6 scale)
- **QualityScorer**: Regression head (1-6 scale)
- **ImageQualityFilter**: Regression head (1-6 scale, filters bad photos)
- **FeatureDetector**: Multi-label classification (36 features)
- **IssueDetector**: Multi-label classification (15 issues)

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for detailed model specifications.
See [docs/SPECIFICATIONS.md](docs/SPECIFICATIONS.md) for full taxonomy and API spec.

## Data Source

PostgreSQL database `madrid_rooms`:
- `rooms` table: ~7k properties, ~70k images
- `apartments` table: ~9.8k properties, ~147k images

Images stored as JSONB arrays with URLs and tags. Existing labels:
- `images[].tag`: Room type (livingRoom, bedroom, kitchen, etc.)
- `vision_condition`: good/bad
- `vision_*_condition`: 1-5 scale per area (walls, bathroom, kitchen, floors)
- `quality_grade`: A/B/C/D

## Environment Variables

Copy `.env.example` to `.env`. Key variables:
- `DATABASE_URL`: PostgreSQL connection for madrid_rooms
- `ANTHROPIC_API_KEY`: For weak labeling pipeline (future)
- `WANDB_API_KEY`: Experiment tracking
- `REDIS_URL`: Cache and task queue
- `S3_BUCKET`: Image storage

## Scoring Standards

**Condition (C1-C6)**: Fannie Mae UAD standard adapted for Spain
- C1: Nuevo/Impecable
- C2: Excelente
- C3: Bueno
- C4: Regular
- C5: Necesita reforma
- C6: Ruinoso

**Quality (Q1-Q6)**: Finish quality
- Q1: Lujo
- Q2: Alta
- Q3: Media-Alta
- Q4: Media
- Q5: Media-Baja
- Q6: Baja

## API Endpoints

- `POST /v1/analyze/image` - Single image analysis
- `POST /v1/analyze/batch` - Multiple images (async)
- `POST /v1/analyze/property` - Full property with aggregation
- `GET /v1/results/{id}` - Get async results
- `GET /health` - Health check

## Code Style

- Use type hints everywhere
- Pydantic for all data validation
- Async where possible
- Tests required for new features
