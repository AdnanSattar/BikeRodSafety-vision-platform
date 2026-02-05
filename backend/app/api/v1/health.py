"""Health check endpoints."""

from datetime import datetime, timezone
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from app.core.config import settings
from app.ml.model_loader import get_model_loader

router = APIRouter()


class HealthResponse(BaseModel):
    """Health check response."""

    status: Literal["healthy", "unhealthy"] = Field(..., description="Health status")
    timestamp: datetime = Field(..., description="Check timestamp")
    version: str = Field(..., description="API version")


class ReadinessResponse(BaseModel):
    """Readiness check response."""

    ready: bool = Field(..., description="Service is ready to handle requests")
    model_loaded: bool = Field(..., description="ML model is loaded")
    model_name: str | None = Field(None, description="Loaded model name")
    model_format: str | None = Field(None, description="Model format (pt/onnx)")
    device: str | None = Field(None, description="Compute device")
    timestamp: datetime = Field(..., description="Check timestamp")


class SystemInfo(BaseModel):
    """System information response."""

    api_version: str = Field(..., description="API version")
    debug_mode: bool = Field(..., description="Debug mode enabled")
    model_path: str = Field(..., description="Configured model path")
    confidence_threshold: float = Field(..., description="Default confidence threshold")
    iou_threshold: float = Field(..., description="Default IOU threshold")
    image_size: int = Field(..., description="Default image size")
    device_preference: str = Field(..., description="Device preference")
    force_fp32: bool = Field(..., description="FP32 mode")


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Basic health check endpoint for load balancers and orchestrators.",
)
async def health_check() -> HealthResponse:
    """
    Perform basic health check.

    Returns:
        HealthResponse indicating service is running
    """
    return HealthResponse(
        status="healthy",
        timestamp=datetime.now(timezone.utc),
        version=settings.api_version,
    )


@router.get(
    "/ready",
    response_model=ReadinessResponse,
    summary="Readiness check",
    description="Check if the service is ready to handle inference requests.",
)
async def readiness_check() -> ReadinessResponse:
    """
    Check if service is ready for inference.

    Returns:
        ReadinessResponse with model loading status
    """
    loader = get_model_loader()

    model_name = None
    model_format = None
    device = None

    if loader.is_loaded:
        model_name = loader.model_path.name if loader.model_path else None
        model_format = loader.model_format
        device = loader.device_info.device_name if loader.device_info else None

    return ReadinessResponse(
        ready=loader.is_loaded,
        model_loaded=loader.is_loaded,
        model_name=model_name,
        model_format=model_format,
        device=device,
        timestamp=datetime.now(timezone.utc),
    )


@router.get(
    "/info",
    response_model=SystemInfo,
    summary="System information",
    description="Get current system configuration.",
)
async def system_info() -> SystemInfo:
    """
    Get system configuration information.

    Returns:
        SystemInfo with current settings
    """
    return SystemInfo(
        api_version=settings.api_version,
        debug_mode=settings.debug,
        model_path=str(settings.model_path),
        confidence_threshold=settings.confidence_threshold,
        iou_threshold=settings.iou_threshold,
        image_size=settings.image_size,
        device_preference=settings.device,
        force_fp32=settings.force_fp32,
    )
