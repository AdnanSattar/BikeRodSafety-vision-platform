"""Training request and response schemas."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class TrainingConfig(BaseModel):
    """Configuration for training a new model."""

    model_base: Literal["yolov8n", "yolov8s", "yolov8m"] = Field(
        default="yolov8n",
        description="Base model architecture",
    )
    epochs: int = Field(
        default=100,
        ge=1,
        le=1000,
        description="Number of training epochs",
    )
    batch_size: int = Field(
        default=4,
        ge=1,
        le=64,
        description="Training batch size",
    )
    image_size: int = Field(
        default=640,
        ge=32,
        le=1280,
        description="Training image size",
    )
    learning_rate: float = Field(
        default=0.0005,
        gt=0,
        le=0.1,
        description="Initial learning rate",
    )
    optimizer: Literal["AdamW", "Adam", "SGD"] = Field(
        default="AdamW",
        description="Optimizer to use",
    )
    patience: int = Field(
        default=50,
        ge=1,
        le=200,
        description="Early stopping patience",
    )
    mosaic: float = Field(
        default=0.4,
        ge=0.0,
        le=1.0,
        description="Mosaic augmentation probability",
    )
    mixup: float = Field(
        default=0.0,
        ge=0.0,
        le=1.0,
        description="Mixup augmentation probability",
    )
    amp: bool = Field(
        default=False,
        description="Enable automatic mixed precision (set False for stability)",
    )
    cos_lr: bool = Field(
        default=True,
        description="Use cosine learning rate scheduler",
    )
    experiment_name: str | None = Field(
        default=None,
        description="Custom experiment name for tracking",
    )


class TrainingMetrics(BaseModel):
    """Training metrics for a single epoch."""

    epoch: int = Field(..., ge=0, description="Epoch number")
    box_loss: float = Field(..., description="Bounding box regression loss")
    cls_loss: float = Field(..., description="Classification loss")
    dfl_loss: float = Field(..., description="Distribution focal loss")
    precision: float = Field(..., ge=0, le=1, description="Precision")
    recall: float = Field(..., ge=0, le=1, description="Recall")
    map50: float = Field(..., ge=0, le=1, description="mAP@50")
    map50_95: float = Field(..., ge=0, le=1, description="mAP@50-95")


class TrainingStatus(BaseModel):
    """Status of a training job."""

    job_id: str = Field(..., description="Unique training job ID")
    status: Literal["pending", "running", "completed", "failed", "cancelled"] = Field(
        ..., description="Current job status"
    )
    progress: float = Field(
        default=0.0, ge=0.0, le=100.0, description="Progress percentage"
    )
    current_epoch: int = Field(default=0, ge=0, description="Current epoch")
    total_epochs: int = Field(..., ge=1, description="Total epochs")
    started_at: datetime | None = Field(default=None, description="Job start time")
    completed_at: datetime | None = Field(
        default=None, description="Job completion time"
    )
    error_message: str | None = Field(
        default=None, description="Error message if failed"
    )
    latest_metrics: TrainingMetrics | None = Field(
        default=None, description="Latest training metrics"
    )
    model_path: str | None = Field(
        default=None, description="Path to best model weights"
    )


class TrainingResponse(BaseModel):
    """Response when triggering training."""

    job_id: str = Field(..., description="Unique training job ID")
    message: str = Field(..., description="Status message")
    config: TrainingConfig = Field(..., description="Training configuration used")


class DatasetInfo(BaseModel):
    """Information about a dataset."""

    name: str = Field(..., description="Dataset name")
    train_images: int = Field(..., ge=0, description="Number of training images")
    val_images: int = Field(..., ge=0, description="Number of validation images")
    classes: list[str] = Field(..., description="Class names")
    data_yaml_path: str = Field(..., description="Path to data.yaml")
