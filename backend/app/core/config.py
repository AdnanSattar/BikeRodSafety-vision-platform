"""Application configuration using Pydantic Settings."""

from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # API Settings
    api_title: str = "RodSafe API"
    api_description: str = "Bike Safety Rod Detection System"
    api_version: str = "1.0.0"
    debug: bool = False

    # Model Settings
    model_path: Path = Field(
        default=Path("../ml-assets/models/best.pt"),
        description="Path to the model file (PT or ONNX)",
    )
    model_format: Literal["pt", "onnx", "auto"] = Field(
        default="auto",
        description="Model format: pt, onnx, or auto-detect from extension",
    )

    # Inference Settings
    confidence_threshold: float = Field(
        default=0.25,
        ge=0.0,
        le=1.0,
        description="Minimum confidence for detections",
    )
    iou_threshold: float = Field(
        default=0.45,
        ge=0.0,
        le=1.0,
        description="IOU threshold for NMS",
    )
    image_size: int = Field(
        default=640,
        ge=32,
        le=1280,
        description="Input image size for inference",
    )

    # Device Settings
    device: Literal["auto", "cpu", "cuda"] = Field(
        default="auto",
        description="Inference device: auto, cpu, or cuda",
    )
    force_fp32: bool = Field(
        default=True,
        description="Force FP32 inference for numerical stability",
    )

    # Logging Settings
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO",
        description="Logging level",
    )
    log_format: Literal["json", "text"] = Field(
        default="json",
        description="Log output format",
    )

    # Server Settings
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, ge=1, le=65535, description="Server port")
    workers: int = Field(default=1, ge=1, le=16, description="Number of workers")

    # CORS Settings
    cors_origins: list[str] = Field(
        default=["*"],
        description="Allowed CORS origins",
    )

    @field_validator("cors_origins", "allowed_image_extensions", "allowed_video_extensions", mode="before")
    @classmethod
    def parse_string_list(cls, v):
        """Parse list fields from comma-separated string or list."""
        if isinstance(v, str):
            # Handle single "*" or comma-separated values
            if v == "*":
                return ["*"]
            return [item.strip() for item in v.split(",") if item.strip()]
        return v

    # Upload Settings
    max_upload_size_mb: int = Field(
        default=100,
        ge=1,
        le=1000,
        description="Maximum upload file size in MB",
    )
    allowed_image_extensions: list[str] = Field(
        default=[".jpg", ".jpeg", ".png", ".bmp", ".webp"],
        description="Allowed image file extensions",
    )
    allowed_video_extensions: list[str] = Field(
        default=[".mp4", ".avi", ".mov", ".mkv", ".webm"],
        description="Allowed video file extensions",
    )

    @field_validator("model_path", mode="before")
    @classmethod
    def resolve_model_path(cls, v: str | Path) -> Path:
        """Convert string to Path and resolve relative paths."""
        return Path(v)

    @property
    def max_upload_size_bytes(self) -> int:
        """Get maximum upload size in bytes."""
        return self.max_upload_size_mb * 1024 * 1024

    def get_model_format(self) -> Literal["pt", "onnx"]:
        """Determine model format from setting or file extension."""
        if self.model_format != "auto":
            return self.model_format

        suffix = self.model_path.suffix.lower()
        if suffix == ".onnx":
            return "onnx"
        return "pt"


# Global settings instance
settings = Settings()
