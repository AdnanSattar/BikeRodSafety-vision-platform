"""Pydantic schemas for request/response models."""

from app.schemas.inference import (
    BoundingBox,
    DetectionResponse,
    ImageInferenceRequest,
    VideoInferenceRequest,
    InferenceConfig,
)
from app.schemas.training import (
    TrainingConfig,
    TrainingStatus,
    TrainingResponse,
)

__all__ = [
    "BoundingBox",
    "DetectionResponse",
    "ImageInferenceRequest",
    "VideoInferenceRequest",
    "InferenceConfig",
    "TrainingConfig",
    "TrainingStatus",
    "TrainingResponse",
]
