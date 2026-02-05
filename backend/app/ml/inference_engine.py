"""Inference engine for running object detection."""

import time
from pathlib import Path
from typing import Generator

import cv2
import numpy as np

from app.core.config import settings
from app.core.logging import get_logger
from app.ml.model_loader import ModelLoader, get_model_loader
from app.schemas.inference import (
    BoundingBox,
    DetectionResponse,
    FrameDetection,
    VideoDetectionResponse,
)

logger = get_logger(__name__)


class InferenceEngine:
    """Engine for running inference on images and videos."""

    def __init__(self, model_loader: ModelLoader | None = None) -> None:
        """
        Initialize inference engine.

        Args:
            model_loader: Optional model loader instance
        """
        self._loader = model_loader or get_model_loader()

    def _ensure_model_loaded(self) -> None:
        """Ensure model is loaded before inference."""
        if not self._loader.is_loaded:
            logger.info("Model not loaded, loading from settings...")
            self._loader.load()

    def detect_image(
        self,
        image: np.ndarray | str | Path,
        confidence_threshold: float | None = None,
        iou_threshold: float | None = None,
    ) -> DetectionResponse:
        """
        Run detection on a single image.

        Args:
            image: Image as numpy array (BGR) or path to image file
            confidence_threshold: Override default confidence threshold
            iou_threshold: Override default IOU threshold

        Returns:
            DetectionResponse with detection results
        """
        self._ensure_model_loaded()

        # Load image if path provided
        if isinstance(image, (str, Path)):
            image = cv2.imread(str(image))
            if image is None:
                raise ValueError(f"Failed to load image: {image}")

        # Get image dimensions
        height, width = image.shape[:2]

        # Use provided thresholds or defaults
        conf = confidence_threshold or settings.confidence_threshold
        iou = iou_threshold or settings.iou_threshold

        # Run inference
        start_time = time.perf_counter()
        results = self._loader.model.predict(
            source=image,
            conf=conf,
            iou=iou,
            imgsz=settings.image_size,
            verbose=False,
        )
        inference_time_ms = (time.perf_counter() - start_time) * 1000

        # Parse results
        detections = self._parse_detections(results[0])

        return DetectionResponse(
            detections=detections,
            inference_time_ms=round(inference_time_ms, 2),
            model_name=self._loader.model_path.name if self._loader.model_path else "unknown",
            model_format=self._loader.model_format or "pt",
            image_width=width,
            image_height=height,
            confidence_threshold=conf,
            iou_threshold=iou,
        )

    def detect_image_bytes(
        self,
        image_bytes: bytes,
        confidence_threshold: float | None = None,
        iou_threshold: float | None = None,
    ) -> DetectionResponse:
        """
        Run detection on image from bytes.

        Args:
            image_bytes: Image data as bytes
            confidence_threshold: Override default confidence threshold
            iou_threshold: Override default IOU threshold

        Returns:
            DetectionResponse with detection results
        """
        # Decode image from bytes
        nparr = np.frombuffer(image_bytes, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if image is None:
            raise ValueError("Failed to decode image from bytes")

        return self.detect_image(image, confidence_threshold, iou_threshold)

    def detect_video(
        self,
        video_path: str | Path,
        confidence_threshold: float | None = None,
        iou_threshold: float | None = None,
        frame_skip: int = 1,
        max_frames: int | None = None,
    ) -> VideoDetectionResponse:
        """
        Run detection on a video file.

        Args:
            video_path: Path to video file
            confidence_threshold: Override default confidence threshold
            iou_threshold: Override default IOU threshold
            frame_skip: Process every Nth frame
            max_frames: Maximum number of frames to process

        Returns:
            VideoDetectionResponse with per-frame results
        """
        self._ensure_model_loaded()

        video_path = Path(video_path)
        if not video_path.exists():
            raise FileNotFoundError(f"Video not found: {video_path}")

        # Open video
        cap = cv2.VideoCapture(str(video_path))
        if not cap.isOpened():
            raise ValueError(f"Failed to open video: {video_path}")

        try:
            fps = cap.get(cv2.CAP_PROP_FPS)
            total_video_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            duration_ms = (total_video_frames / fps) * 1000 if fps > 0 else 0

            # Use provided thresholds or defaults
            conf = confidence_threshold or settings.confidence_threshold
            iou = iou_threshold or settings.iou_threshold

            frame_results: list[FrameDetection] = []
            total_inference_time = 0.0
            frames_processed = 0
            frame_index = 0

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                # Skip frames if needed
                if frame_index % frame_skip != 0:
                    frame_index += 1
                    continue

                # Check max frames limit
                if max_frames and frames_processed >= max_frames:
                    break

                # Run inference
                start_time = time.perf_counter()
                results = self._loader.model.predict(
                    source=frame,
                    conf=conf,
                    iou=iou,
                    imgsz=settings.image_size,
                    verbose=False,
                )
                inference_time_ms = (time.perf_counter() - start_time) * 1000
                total_inference_time += inference_time_ms

                # Parse detections
                detections = self._parse_detections(results[0])
                timestamp_ms = (frame_index / fps) * 1000 if fps > 0 else 0

                frame_results.append(
                    FrameDetection(
                        frame_index=frame_index,
                        timestamp_ms=round(timestamp_ms, 2),
                        detections=detections,
                        inference_time_ms=round(inference_time_ms, 2),
                    )
                )

                frames_processed += 1
                frame_index += 1

        finally:
            cap.release()

        avg_inference_time = (
            total_inference_time / frames_processed if frames_processed > 0 else 0
        )

        return VideoDetectionResponse(
            frames=frame_results,
            total_frames=frames_processed,
            video_fps=fps,
            video_duration_ms=round(duration_ms, 2),
            total_inference_time_ms=round(total_inference_time, 2),
            average_inference_time_ms=round(avg_inference_time, 2),
            model_name=self._loader.model_path.name if self._loader.model_path else "unknown",
            model_format=self._loader.model_format or "pt",
        )

    def detect_video_generator(
        self,
        video_path: str | Path,
        confidence_threshold: float | None = None,
        iou_threshold: float | None = None,
        frame_skip: int = 1,
    ) -> Generator[FrameDetection, None, None]:
        """
        Generator that yields frame-by-frame detections.

        Args:
            video_path: Path to video file
            confidence_threshold: Override default confidence threshold
            iou_threshold: Override default IOU threshold
            frame_skip: Process every Nth frame

        Yields:
            FrameDetection for each processed frame
        """
        self._ensure_model_loaded()

        video_path = Path(video_path)
        cap = cv2.VideoCapture(str(video_path))

        if not cap.isOpened():
            raise ValueError(f"Failed to open video: {video_path}")

        try:
            fps = cap.get(cv2.CAP_PROP_FPS)
            conf = confidence_threshold or settings.confidence_threshold
            iou = iou_threshold or settings.iou_threshold

            frame_index = 0

            while True:
                ret, frame = cap.read()
                if not ret:
                    break

                if frame_index % frame_skip != 0:
                    frame_index += 1
                    continue

                start_time = time.perf_counter()
                results = self._loader.model.predict(
                    source=frame,
                    conf=conf,
                    iou=iou,
                    imgsz=settings.image_size,
                    verbose=False,
                )
                inference_time_ms = (time.perf_counter() - start_time) * 1000

                detections = self._parse_detections(results[0])
                timestamp_ms = (frame_index / fps) * 1000 if fps > 0 else 0

                yield FrameDetection(
                    frame_index=frame_index,
                    timestamp_ms=round(timestamp_ms, 2),
                    detections=detections,
                    inference_time_ms=round(inference_time_ms, 2),
                )

                frame_index += 1

        finally:
            cap.release()

    def _parse_detections(self, result) -> list[BoundingBox]:
        """
        Parse YOLO results into BoundingBox list.

        Args:
            result: Single YOLO result object

        Returns:
            List of BoundingBox detections
        """
        detections: list[BoundingBox] = []

        if result.boxes is None or len(result.boxes) == 0:
            return detections

        boxes = result.boxes
        xyxy = boxes.xyxy.cpu().numpy() if hasattr(boxes.xyxy, 'cpu') else boxes.xyxy
        confs = boxes.conf.cpu().numpy() if hasattr(boxes.conf, 'cpu') else boxes.conf
        classes = boxes.cls.cpu().numpy() if hasattr(boxes.cls, 'cpu') else boxes.cls

        # Get class names from model if available
        if hasattr(result, 'names'):
            class_names = result.names
        else:
            class_names = {0: "rod"}

        for i in range(len(boxes)):
            x1, y1, x2, y2 = xyxy[i]
            conf = float(confs[i])
            cls_id = int(classes[i])
            cls_name = class_names.get(cls_id, f"class_{cls_id}")

            detections.append(
                BoundingBox(
                    x1=float(x1),
                    y1=float(y1),
                    x2=float(x2),
                    y2=float(y2),
                    confidence=round(conf, 4),
                    class_id=cls_id,
                    class_name=cls_name,
                )
            )

        return detections

    def annotate_image(
        self,
        image: np.ndarray,
        detections: list[BoundingBox],
        color: tuple[int, int, int] = (0, 255, 0),
        thickness: int = 2,
        font_scale: float = 0.6,
    ) -> np.ndarray:
        """
        Draw bounding boxes on image.

        Args:
            image: Input image (BGR)
            detections: List of detections to draw
            color: Box color (BGR)
            thickness: Line thickness
            font_scale: Font scale for labels

        Returns:
            Annotated image
        """
        annotated = image.copy()

        for det in detections:
            x1, y1 = int(det.x1), int(det.y1)
            x2, y2 = int(det.x2), int(det.y2)

            # Draw box
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, thickness)

            # Draw label
            label = f"{det.class_name} {det.confidence:.2f}"
            label_size, _ = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, font_scale, thickness
            )
            label_y = max(y1 - 10, label_size[1] + 10)

            cv2.rectangle(
                annotated,
                (x1, label_y - label_size[1] - 5),
                (x1 + label_size[0], label_y + 5),
                color,
                -1,
            )
            cv2.putText(
                annotated,
                label,
                (x1, label_y),
                cv2.FONT_HERSHEY_SIMPLEX,
                font_scale,
                (0, 0, 0),
                thickness,
            )

        return annotated


# Global inference engine instance
_inference_engine: InferenceEngine | None = None


def get_inference_engine() -> InferenceEngine:
    """Get the global inference engine instance."""
    global _inference_engine
    if _inference_engine is None:
        _inference_engine = InferenceEngine()
    return _inference_engine
