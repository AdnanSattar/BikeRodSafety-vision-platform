"""Inference API endpoints."""

import io
import tempfile
from pathlib import Path
from typing import Annotated

import cv2
import numpy as np
from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import Response, StreamingResponse

from app.core.config import settings
from app.core.logging import get_logger
from app.ml.inference_engine import get_inference_engine
from app.ml.model_loader import get_model_loader
from app.schemas.inference import (
    DetectionResponse,
    InferenceConfig,
    VideoDetectionResponse,
)
from app.services.video_service import get_video_service

logger = get_logger(__name__)

router = APIRouter()


def validate_image_extension(filename: str) -> None:
    """Validate image file extension."""
    ext = Path(filename).suffix.lower()
    if ext not in settings.allowed_image_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid image format. Allowed: {settings.allowed_image_extensions}",
        )


def validate_video_extension(filename: str) -> None:
    """Validate video file extension."""
    ext = Path(filename).suffix.lower()
    if ext not in settings.allowed_video_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid video format. Allowed: {settings.allowed_video_extensions}",
        )


def validate_file_size(size: int) -> None:
    """Validate file size."""
    if size > settings.max_upload_size_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File too large. Maximum size: {settings.max_upload_size_mb}MB",
        )


@router.get(
    "/config",
    response_model=InferenceConfig,
    summary="Get inference configuration",
    description="Get current inference settings and model status.",
)
async def get_config() -> InferenceConfig:
    """
    Get current inference configuration.

    Returns:
        InferenceConfig with current settings
    """
    loader = get_model_loader()

    return InferenceConfig(
        model_path=str(loader.model_path) if loader.model_path else str(settings.model_path),
        model_format=loader.model_format or settings.get_model_format(),
        confidence_threshold=settings.confidence_threshold,
        iou_threshold=settings.iou_threshold,
        image_size=settings.image_size,
        device=loader.device_info.device_name if loader.device_info else settings.device,
        force_fp32=settings.force_fp32,
        model_loaded=loader.is_loaded,
    )


@router.post(
    "/image",
    response_model=DetectionResponse,
    summary="Detect objects in image",
    description="Upload an image and receive object detection results.",
)
async def detect_image(
    file: Annotated[UploadFile, File(description="Image file to analyze")],
    confidence: Annotated[
        float | None,
        Query(ge=0.0, le=1.0, description="Confidence threshold override"),
    ] = None,
    iou: Annotated[
        float | None,
        Query(ge=0.0, le=1.0, description="IOU threshold override"),
    ] = None,
) -> DetectionResponse:
    """
    Run object detection on uploaded image.

    Args:
        file: Uploaded image file
        confidence: Optional confidence threshold override
        iou: Optional IOU threshold override

    Returns:
        DetectionResponse with bounding boxes and metadata
    """
    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    validate_image_extension(file.filename)

    # Read file content
    content = await file.read()
    validate_file_size(len(content))

    # Run inference
    try:
        engine = get_inference_engine()
        result = engine.detect_image_bytes(
            image_bytes=content,
            confidence_threshold=confidence,
            iou_threshold=iou,
        )
        return result
    except Exception as e:
        logger.error(f"Inference failed: {e}")
        raise HTTPException(status_code=500, detail=f"Inference failed: {str(e)}")


@router.post(
    "/image/annotated",
    summary="Get annotated image with detections",
    description="Upload an image and receive annotated image with bounding boxes.",
    responses={
        200: {
            "content": {"image/jpeg": {}},
            "description": "Annotated image with detection boxes",
        }
    },
)
async def detect_image_annotated(
    file: Annotated[UploadFile, File(description="Image file to analyze")],
    confidence: Annotated[
        float | None,
        Query(ge=0.0, le=1.0, description="Confidence threshold override"),
    ] = None,
    iou: Annotated[
        float | None,
        Query(ge=0.0, le=1.0, description="IOU threshold override"),
    ] = None,
) -> Response:
    """
    Run detection and return annotated image.

    Args:
        file: Uploaded image file
        confidence: Optional confidence threshold override
        iou: Optional IOU threshold override

    Returns:
        JPEG image with detection boxes drawn
    """
    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    validate_image_extension(file.filename)

    # Read and decode image
    content = await file.read()
    validate_file_size(len(content))

    nparr = np.frombuffer(content, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if image is None:
        raise HTTPException(status_code=400, detail="Failed to decode image")

    # Run inference
    try:
        engine = get_inference_engine()
        result = engine.detect_image(
            image=image,
            confidence_threshold=confidence,
            iou_threshold=iou,
        )

        # Annotate image
        annotated = engine.annotate_image(image, result.detections)

        # Encode to JPEG
        _, buffer = cv2.imencode(".jpg", annotated, [cv2.IMWRITE_JPEG_QUALITY, 90])

        return Response(
            content=buffer.tobytes(),
            media_type="image/jpeg",
            headers={
                "X-Detection-Count": str(len(result.detections)),
                "X-Inference-Time-Ms": str(result.inference_time_ms),
            },
        )
    except Exception as e:
        logger.error(f"Inference failed: {e}")
        raise HTTPException(status_code=500, detail=f"Inference failed: {str(e)}")


@router.post(
    "/video",
    response_model=VideoDetectionResponse,
    summary="Detect objects in video",
    description="Upload a video and receive per-frame detection results.",
)
async def detect_video(
    file: Annotated[UploadFile, File(description="Video file to analyze")],
    confidence: Annotated[
        float | None,
        Query(ge=0.0, le=1.0, description="Confidence threshold override"),
    ] = None,
    iou: Annotated[
        float | None,
        Query(ge=0.0, le=1.0, description="IOU threshold override"),
    ] = None,
    frame_skip: Annotated[
        int,
        Query(ge=1, description="Process every Nth frame"),
    ] = 1,
    max_frames: Annotated[
        int | None,
        Query(ge=1, description="Maximum frames to process"),
    ] = None,
) -> VideoDetectionResponse:
    """
    Run object detection on uploaded video.

    Args:
        file: Uploaded video file
        confidence: Optional confidence threshold override
        iou: Optional IOU threshold override
        frame_skip: Process every Nth frame
        max_frames: Maximum frames to process

    Returns:
        VideoDetectionResponse with per-frame results
    """
    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    validate_video_extension(file.filename)

    # Read and save to temp file
    content = await file.read()
    validate_file_size(len(content))

    video_service = get_video_service()
    temp_path = await video_service.save_upload(content, file.filename)

    try:
        # Run inference
        engine = get_inference_engine()
        result = engine.detect_video(
            video_path=temp_path,
            confidence_threshold=confidence,
            iou_threshold=iou,
            frame_skip=frame_skip,
            max_frames=max_frames,
        )
        return result
    except Exception as e:
        logger.error(f"Video inference failed: {e}")
        raise HTTPException(status_code=500, detail=f"Inference failed: {str(e)}")
    finally:
        # Clean up temp file
        try:
            temp_path.unlink()
        except Exception:
            pass


@router.post(
    "/video/annotated",
    summary="Get annotated video with detections",
    description="Upload a video and receive annotated video with bounding boxes.",
    responses={
        200: {
            "content": {"video/mp4": {}},
            "description": "Annotated video with detection boxes",
        }
    },
)
async def detect_video_annotated(
    file: Annotated[UploadFile, File(description="Video file to analyze")],
    confidence: Annotated[
        float | None,
        Query(ge=0.0, le=1.0, description="Confidence threshold override"),
    ] = None,
    iou: Annotated[
        float | None,
        Query(ge=0.0, le=1.0, description="IOU threshold override"),
    ] = None,
    frame_skip: Annotated[
        int,
        Query(ge=1, description="Process every Nth frame"),
    ] = 1,
) -> Response:
    """
    Run detection on video and return annotated video with bounding boxes.

    Args:
        file: Uploaded video file
        confidence: Optional confidence threshold override
        iou: Optional IOU threshold override
        frame_skip: Process every Nth frame

    Returns:
        MP4 video with detection boxes drawn on each frame
    """
    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    validate_video_extension(file.filename)

    # Read and save to temp file
    content = await file.read()
    validate_file_size(len(content))

    video_service = get_video_service()
    temp_input_path = await video_service.save_upload(content, file.filename)
    temp_output_path = temp_input_path.with_suffix(".annotated.mp4")
    temp_h264_path = temp_input_path.with_suffix(".annotated.h264.mp4")

    try:
        engine = get_inference_engine()

        def annotate_frame(frame: np.ndarray, frame_index: int) -> np.ndarray:
            """Run detection and annotate a single frame."""
            result = engine.detect_image(
                image=frame,
                confidence_threshold=confidence,
                iou_threshold=iou,
            )
            return engine.annotate_image(frame, result.detections)

        # Create annotated video with OpenCV
        video_service.create_annotated_video(
            video_path=temp_input_path,
            output_path=temp_output_path,
            annotate_fn=annotate_frame,
            frame_skip=frame_skip,
            codec="mp4v",  # MPEG-4 codec - widely available
        )

        # Verify output file was created
        if not temp_output_path.exists():
            raise HTTPException(
                status_code=500,
                detail="Failed to create annotated video - codec may not be available"
            )

        # Convert to H.264 for browser compatibility
        video_service.convert_to_h264(temp_output_path, temp_h264_path)

        # Read the H.264 video
        with open(temp_h264_path, "rb") as f:
            video_content = f.read()

        return Response(
            content=video_content,
            media_type="video/mp4",
            headers={
                "Content-Disposition": f'inline; filename="annotated_{file.filename}"',
            },
        )
    except Exception as e:
        logger.error(f"Video annotation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Video annotation failed: {str(e)}")
    finally:
        # Clean up temp files
        try:
            temp_input_path.unlink()
        except Exception:
            pass
        try:
            temp_output_path.unlink()
        except Exception:
            pass
        try:
            temp_h264_path.unlink()
        except Exception:
            pass


@router.post(
    "/video/stream",
    summary="Stream video detection results",
    description="Upload a video and stream detection results frame-by-frame.",
)
async def detect_video_stream(
    file: Annotated[UploadFile, File(description="Video file to analyze")],
    confidence: Annotated[
        float | None,
        Query(ge=0.0, le=1.0, description="Confidence threshold override"),
    ] = None,
    iou: Annotated[
        float | None,
        Query(ge=0.0, le=1.0, description="IOU threshold override"),
    ] = None,
    frame_skip: Annotated[
        int,
        Query(ge=1, description="Process every Nth frame"),
    ] = 1,
) -> StreamingResponse:
    """
    Stream video detection results as NDJSON.

    Args:
        file: Uploaded video file
        confidence: Optional confidence threshold override
        iou: Optional IOU threshold override
        frame_skip: Process every Nth frame

    Returns:
        StreamingResponse with NDJSON frame detections
    """
    import json

    # Validate file
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    validate_video_extension(file.filename)

    # Read and save to temp file
    content = await file.read()
    validate_file_size(len(content))

    video_service = get_video_service()
    temp_path = await video_service.save_upload(content, file.filename)

    async def generate():
        try:
            engine = get_inference_engine()
            for frame_det in engine.detect_video_generator(
                video_path=temp_path,
                confidence_threshold=confidence,
                iou_threshold=iou,
                frame_skip=frame_skip,
            ):
                yield json.dumps(frame_det.model_dump()) + "\n"
        finally:
            try:
                temp_path.unlink()
            except Exception:
                pass

    return StreamingResponse(
        generate(),
        media_type="application/x-ndjson",
    )


@router.post(
    "/reload",
    summary="Reload model",
    description="Reload the inference model from disk.",
)
async def reload_model(
    model_path: Annotated[
        str | None,
        Query(description="Optional new model path"),
    ] = None,
) -> dict:
    """
    Reload the inference model.

    Args:
        model_path: Optional new model path

    Returns:
        Status message
    """
    try:
        loader = get_model_loader()
        path = Path(model_path) if model_path else None
        loader.load(model_path=path, force_reload=True)

        return {
            "status": "success",
            "message": "Model reloaded successfully",
            "model_path": str(loader.model_path),
            "model_format": loader.model_format,
        }
    except Exception as e:
        logger.error(f"Model reload failed: {e}")
        raise HTTPException(status_code=500, detail=f"Model reload failed: {str(e)}")
