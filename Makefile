.PHONY: install install-dev install-training test lint format check api docker-build docker-up download-images train-room train-condition

# Installation
install:
	pip install -e .

install-dev:
	pip install -e ".[dev]"

install-training:
	pip install -e ".[training]"

install-all:
	pip install -e ".[all]"

# Development
test:
	pytest tests/ -v

test-cov:
	pytest tests/ -v --cov=src --cov-report=term-missing

lint:
	ruff check src/ tests/ training/

format:
	ruff format src/ tests/ training/

check: lint
	mypy src/

# API
api:
	uvicorn src.api.main:app --reload

api-prod:
	uvicorn src.api.main:app --host 0.0.0.0 --port 8000

# Docker
docker-build:
	docker-compose build

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

# Data
download-images-rooms:
	python scripts/download_images.py --table rooms --limit 5000

download-images-apartments:
	python scripts/download_images.py --table apartments --limit 5000

# Training
train-room:
	python training/scripts/train_room.py --config training/configs/room.yaml

train-condition:
	python training/scripts/train_condition.py --config training/configs/condition.yaml

train-quality:
	python training/scripts/train_quality.py --config training/configs/quality.yaml

# Export
export-onnx:
	python training/scripts/export_onnx.py --model $(MODEL) --checkpoint $(CHECKPOINT)

# Clean
clean:
	rm -rf __pycache__ .pytest_cache .mypy_cache .ruff_cache
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
