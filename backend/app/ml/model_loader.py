"""Model loading utilities for PT and ONNX formats."""

from pathlib import Path
from typing import Literal, Protocol

import numpy as np
import onnxruntime as ort
import torch
from ultralytics import YOLO

from app.core.config import settings
from app.core.device import DeviceInfo, get_device
from app.core.logging import get_logger

logger = get_logger(__name__)


class ModelProtocol(Protocol):
    """Protocol for model inference interface."""

    def predict(
        self,
        source: np.ndarray,
        conf: float,
        iou: float,
        imgsz: int,
        verbose: bool,
    ) -> list:
        """Run inference on input."""
        ...


class ONNXModel:
    """ONNX Runtime model wrapper matching Ultralytics interface."""

    def __init__(
        self,
        model_path: Path,
        device_info: DeviceInfo,
        class_names: dict[int, str] | None = None,
    ) -> None:
        """
        Initialize ONNX model.

        Args:
            model_path: Path to ONNX model file
            device_info: Device configuration
            class_names: Optional class ID to name mapping
        """
        self.model_path = model_path
        self.device_info = device_info
        self.class_names = class_names or {0: "rod"}

        # Configure ONNX Runtime session
        providers = self._get_providers()
        sess_options = ort.SessionOptions()
        sess_options.graph_optimization_level = (
            ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        )

        logger.info(f"Loading ONNX model from {model_path}")
        self.session = ort.InferenceSession(
            str(model_path),
            sess_options=sess_options,
            providers=providers,
        )

        # Get model metadata
        self.input_name = self.session.get_inputs()[0].name
        self.input_shape = self.session.get_inputs()[0].shape
        self.output_names = [o.name for o in self.session.get_outputs()]

        logger.info(
            f"ONNX model loaded: input={self.input_name}, shape={self.input_shape}"
        )

    def _get_providers(self) -> list[str]:
        """Get ONNX Runtime execution providers."""
        if self.device_info.is_gpu:
            return ["CUDAExecutionProvider", "CPUExecutionProvider"]
        return ["CPUExecutionProvider"]

    def predict(
        self,
        source: np.ndarray,
        conf: float = 0.25,
        iou: float = 0.45,
        imgsz: int = 640,
        verbose: bool = False,
    ) -> list:
        """
        Run ONNX inference.

        Args:
            source: Input image (HWC, BGR, uint8)
            conf: Confidence threshold
            iou: IOU threshold for NMS
            imgsz: Input image size
            verbose: Enable verbose output

        Returns:
            List of detection results (Ultralytics-compatible format)
        """
        import cv2

        # Preprocess
        original_shape = source.shape[:2]
        img = cv2.resize(source, (imgsz, imgsz))
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img = img.astype(np.float32) / 255.0
        img = np.transpose(img, (2, 0, 1))  # HWC -> CHW
        img = np.expand_dims(img, axis=0)  # Add batch dimension

        # Run inference
        outputs = self.session.run(self.output_names, {self.input_name: img})

        # Parse outputs and apply NMS
        results = self._postprocess(
            outputs[0], original_shape, imgsz, conf, iou
        )

        return [results]

    def _postprocess(
        self,
        output: np.ndarray,
        original_shape: tuple[int, int],
        imgsz: int,
        conf_threshold: float,
        iou_threshold: float,
    ) -> "ONNXResults":
        """
        Postprocess ONNX output.

        Args:
            output: Raw model output
            original_shape: Original image (H, W)
            imgsz: Model input size
            conf_threshold: Confidence threshold
            iou_threshold: IOU threshold

        Returns:
            ONNXResults object
        """
        import cv2

        # Output shape: [1, num_classes + 4, num_predictions]
        # Transpose to [num_predictions, num_classes + 4]
        predictions = output[0].T

        # Extract boxes and scores
        boxes = predictions[:, :4]  # x_center, y_center, width, height
        scores = predictions[:, 4:]

        # Get max confidence and class
        confidences = np.max(scores, axis=1)
        class_ids = np.argmax(scores, axis=1)

        # Filter by confidence
        mask = confidences >= conf_threshold
        boxes = boxes[mask]
        confidences = confidences[mask]
        class_ids = class_ids[mask]

        if len(boxes) == 0:
            return ONNXResults(
                boxes=np.array([]),
                confidences=np.array([]),
                class_ids=np.array([]),
                class_names=self.class_names,
                original_shape=original_shape,
            )

        # Convert from center format to corner format
        x_center, y_center, width, height = boxes.T
        x1 = x_center - width / 2
        y1 = y_center - height / 2
        x2 = x_center + width / 2
        y2 = y_center + height / 2

        # Scale to original image size
        scale_x = original_shape[1] / imgsz
        scale_y = original_shape[0] / imgsz
        x1 *= scale_x
        x2 *= scale_x
        y1 *= scale_y
        y2 *= scale_y

        boxes = np.stack([x1, y1, x2, y2], axis=1)

        # Apply NMS
        indices = cv2.dnn.NMSBoxes(
            boxes.tolist(),
            confidences.tolist(),
            conf_threshold,
            iou_threshold,
        )

        if len(indices) > 0:
            indices = indices.flatten()
            boxes = boxes[indices]
            confidences = confidences[indices]
            class_ids = class_ids[indices]

        return ONNXResults(
            boxes=boxes,
            confidences=confidences,
            class_ids=class_ids,
            class_names=self.class_names,
            original_shape=original_shape,
        )


class ONNXResults:
    """ONNX inference results matching Ultralytics Results interface."""

    def __init__(
        self,
        boxes: np.ndarray,
        confidences: np.ndarray,
        class_ids: np.ndarray,
        class_names: dict[int, str],
        original_shape: tuple[int, int],
    ) -> None:
        """Initialize results."""
        self._boxes = boxes
        self._confidences = confidences
        self._class_ids = class_ids
        self._class_names = class_names
        self.orig_shape = original_shape

    @property
    def boxes(self) -> "ONNXBoxes":
        """Get boxes in Ultralytics-compatible format."""
        return ONNXBoxes(
            self._boxes,
            self._confidences,
            self._class_ids,
            self._class_names,
        )


class ONNXBoxes:
    """ONNX boxes matching Ultralytics Boxes interface."""

    def __init__(
        self,
        boxes: np.ndarray,
        confidences: np.ndarray,
        class_ids: np.ndarray,
        class_names: dict[int, str],
    ) -> None:
        """Initialize boxes."""
        self._boxes = boxes
        self._confidences = confidences
        self._class_ids = class_ids
        self._class_names = class_names

    @property
    def xyxy(self) -> np.ndarray:
        """Get boxes in xyxy format."""
        return self._boxes

    @property
    def conf(self) -> np.ndarray:
        """Get confidence scores."""
        return self._confidences

    @property
    def cls(self) -> np.ndarray:
        """Get class IDs."""
        return self._class_ids

    def __len__(self) -> int:
        """Get number of boxes."""
        return len(self._boxes)


class ModelLoader:
    """Singleton model loader for PT and ONNX formats."""

    _instance: "ModelLoader | None" = None
    _model: ModelProtocol | YOLO | ONNXModel | None = None
    _model_path: Path | None = None
    _model_format: Literal["pt", "onnx"] | None = None
    _device_info: DeviceInfo | None = None

    def __new__(cls) -> "ModelLoader":
        """Singleton pattern."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def load(
        self,
        model_path: Path | None = None,
        model_format: Literal["pt", "onnx", "auto"] = "auto",
        force_reload: bool = False,
    ) -> None:
        """
        Load model from file.

        Args:
            model_path: Path to model file (uses settings if None)
            model_format: Model format (auto-detect from extension if 'auto')
            force_reload: Force reload even if model is already loaded
        """
        path = model_path or settings.model_path
        path = Path(path)

        if not path.exists():
            raise FileNotFoundError(f"Model not found: {path}")

        # Determine format
        if model_format == "auto":
            fmt: Literal["pt", "onnx"] = "onnx" if path.suffix == ".onnx" else "pt"
        else:
            fmt = model_format

        # Skip if already loaded
        if (
            not force_reload
            and self._model is not None
            and self._model_path == path
            and self._model_format == fmt
        ):
            logger.info(f"Model already loaded: {path}")
            return

        # Get device configuration
        self._device_info = get_device(
            preference=settings.device,
            force_fp32=settings.force_fp32,
        )

        logger.info(f"Loading model: {path} (format={fmt})")

        if fmt == "onnx":
            self._model = ONNXModel(path, self._device_info)
        else:
            # Load PyTorch model via Ultralytics
            self._model = YOLO(str(path))

            # Move to appropriate device
            if self._device_info.is_gpu:
                self._model.to(self._device_info.torch_device)

            # Ensure FP32
            if settings.force_fp32:
                self._model.model.float()

        self._model_path = path
        self._model_format = fmt

        logger.info(
            f"Model loaded successfully: {path.name} on {self._device_info.device_name}"
        )

    def unload(self) -> None:
        """Unload the current model."""
        if self._model is not None:
            del self._model
            self._model = None
            self._model_path = None
            self._model_format = None

            # Clear CUDA cache if using GPU
            if self._device_info and self._device_info.is_gpu:
                torch.cuda.empty_cache()

            logger.info("Model unloaded")

    @property
    def model(self) -> YOLO | ONNXModel:
        """Get the loaded model."""
        if self._model is None:
            raise RuntimeError("Model not loaded. Call load() first.")
        return self._model

    @property
    def model_path(self) -> Path | None:
        """Get the current model path."""
        return self._model_path

    @property
    def model_format(self) -> Literal["pt", "onnx"] | None:
        """Get the current model format."""
        return self._model_format

    @property
    def device_info(self) -> DeviceInfo | None:
        """Get device information."""
        return self._device_info

    @property
    def is_loaded(self) -> bool:
        """Check if a model is loaded."""
        return self._model is not None


# Global model loader instance
_model_loader: ModelLoader | None = None


def get_model_loader() -> ModelLoader:
    """Get the global model loader instance."""
    global _model_loader
    if _model_loader is None:
        _model_loader = ModelLoader()
    return _model_loader
