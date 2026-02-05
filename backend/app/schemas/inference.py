"""Inference request and response schemas."""

from typing import Literal

from pydantic import BaseModel, Field


class BoundingBox(BaseModel):
    """Bounding box detection result."""

    x1: float = Field(..., description="Top-left x coordinate")
    y1: float = Field(..., description="Top-left y coordinate")
    x2: float = Field(..., description="Bottom-right x coordinate")
    y2: float = Field(..., description="Bottom-right y coordinate")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Detection confidence")
    class_id: int = Field(..., ge=0, description="Class ID")
    class_name: str = Field(..., description="Class name")

    @property
    def width(self) -> float:
        """Get bounding box width."""
        return self.x2 - self.x1

    @property
    def height(self) -> float:
        """Get bounding box height."""
        return self.y2 - self.y1

    @property
    def area(self) -> float:
        """Get bounding box area."""
        return self.width * self.height

    @property
    def center(self) -> tuple[float, float]:
        """Get bounding box center point."""
        return ((self.x1 + self.x2) / 2, (self.y1 + self.y2) / 2)


class DetectionResponse(BaseModel):
    """Response from image inference."""

    detections: list[BoundingBox] = Field(
        default_factory=list, description="List of detected objects"
    )
    inference_time_ms: float = Field(..., description="Inference time in milliseconds")
    model_name: str = Field(..., description="Model filename used for inference")
    model_format: Literal["pt", "onnx"] = Field(..., description="Model format")
    image_width: int = Field(..., description="Original image width")
    image_height: int = Field(..., description="Original image height")
    confidence_threshold: float = Field(..., description="Confidence threshold used")
    iou_threshold: float = Field(..., description="IOU threshold used")

    @property
    def detection_count(self) -> int:
        """Get number of detections."""
        return len(self.detections)


class FrameDetection(BaseModel):
    """Detection result for a single video frame."""

    frame_index: int = Field(..., ge=0, description="Frame index in video")
    timestamp_ms: float = Field(..., ge=0, description="Frame timestamp in milliseconds")
    detections: list[BoundingBox] = Field(
        default_factory=list, description="Detections in this frame"
    )
    inference_time_ms: float = Field(..., description="Inference time for this frame")


class VideoDetectionResponse(BaseModel):
    """Response from video inference."""

    frames: list[FrameDetection] = Field(
        default_factory=list, description="Per-frame detection results"
    )
    total_frames: int = Field(..., description="Total frames processed")
    video_fps: float = Field(..., description="Video frames per second")
    video_duration_ms: float = Field(..., description="Video duration in milliseconds")
    total_inference_time_ms: float = Field(
        ..., description="Total inference time in milliseconds"
    )
    average_inference_time_ms: float = Field(
        ..., description="Average inference time per frame"
    )
    model_name: str = Field(..., description="Model filename used")
    model_format: Literal["pt", "onnx"] = Field(..., description="Model format")

    @property
    def total_detections(self) -> int:
        """Get total detections across all frames."""
        return sum(len(frame.detections) for frame in self.frames)


class ImageInferenceRequest(BaseModel):
    """Request parameters for image inference."""

    confidence_threshold: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Override default confidence threshold",
    )
    iou_threshold: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Override default IOU threshold",
    )
    return_image: bool = Field(
        default=False,
        description="Return annotated image in response",
    )


class VideoInferenceRequest(BaseModel):
    """Request parameters for video inference."""

    confidence_threshold: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Override default confidence threshold",
    )
    iou_threshold: float | None = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Override default IOU threshold",
    )
    frame_skip: int = Field(
        default=1,
        ge=1,
        description="Process every Nth frame (1 = all frames)",
    )
    max_frames: int | None = Field(
        default=None,
        ge=1,
        description="Maximum frames to process",
    )
    return_video: bool = Field(
        default=False,
        description="Return annotated video file",
    )


class InferenceConfig(BaseModel):
    """Current inference configuration."""

    model_path: str = Field(..., description="Path to loaded model")
    model_format: Literal["pt", "onnx"] = Field(..., description="Model format")
    confidence_threshold: float = Field(..., description="Default confidence threshold")
    iou_threshold: float = Field(..., description="Default IOU threshold")
    image_size: int = Field(..., description="Input image size")
    device: str = Field(..., description="Compute device (cpu/cuda)")
    force_fp32: bool = Field(..., description="FP32 mode enabled")
    model_loaded: bool = Field(..., description="Model is loaded and ready")
