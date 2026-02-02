"""Application configuration."""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_prefix: str = "/v1"
    debug: bool = False

    # Database
    database_url: str = "postgresql://postgres:postgres@localhost:5432/madrid_rooms"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # Storage
    s3_bucket: str = "real-estate-vision"
    s3_endpoint: str | None = None  # For MinIO local dev
    aws_access_key_id: str | None = None
    aws_secret_access_key: str | None = None

    # Models
    models_dir: str = "./models"
    device: Literal["cpu", "cuda"] = "cpu"

    # Image processing
    image_size: int = 224
    image_quality_threshold: float = 3.0  # Discard images with quality score >= this

    # Rate limiting
    rate_limit_requests: int = 60
    rate_limit_period: int = 60  # seconds

    # External APIs (for future weak labeling)
    anthropic_api_key: str | None = None
    wandb_api_key: str | None = None


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
