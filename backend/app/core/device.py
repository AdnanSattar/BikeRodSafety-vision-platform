"""Device detection and management for CPU/GPU inference."""

from dataclasses import dataclass
from typing import Literal

import torch

from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class DeviceInfo:
    """Information about the compute device."""

    device_type: Literal["cpu", "cuda"]
    device_name: str
    device_index: int | None
    cuda_available: bool
    cuda_version: str | None
    gpu_name: str | None
    gpu_memory_gb: float | None
    force_fp32: bool

    @property
    def torch_device(self) -> torch.device:
        """Get torch device object."""
        if self.device_type == "cuda" and self.device_index is not None:
            return torch.device(f"cuda:{self.device_index}")
        return torch.device(self.device_type)

    @property
    def is_gpu(self) -> bool:
        """Check if using GPU."""
        return self.device_type == "cuda"


def get_device(
    preference: Literal["auto", "cpu", "cuda"] = "auto",
    force_fp32: bool = True,
    device_index: int = 0,
) -> DeviceInfo:
    """
    Detect and configure the compute device.

    Args:
        preference: Device preference ('auto', 'cpu', or 'cuda')
        force_fp32: Force FP32 precision for numerical stability
        device_index: CUDA device index if using GPU

    Returns:
        DeviceInfo with device configuration
    """
    cuda_available = torch.cuda.is_available()
    cuda_version = torch.version.cuda if cuda_available else None

    # Determine device type
    if preference == "cuda":
        if not cuda_available:
            logger.warning("CUDA requested but not available, falling back to CPU")
            device_type: Literal["cpu", "cuda"] = "cpu"
        else:
            device_type = "cuda"
    elif preference == "cpu":
        device_type = "cpu"
    else:  # auto
        device_type = "cuda" if cuda_available else "cpu"

    # Get GPU info if using CUDA
    gpu_name: str | None = None
    gpu_memory_gb: float | None = None

    if device_type == "cuda" and cuda_available:
        try:
            gpu_name = torch.cuda.get_device_name(device_index)
            gpu_memory_bytes = torch.cuda.get_device_properties(
                device_index
            ).total_memory
            gpu_memory_gb = round(gpu_memory_bytes / (1024**3), 2)
        except Exception as e:
            logger.warning(f"Failed to get GPU info: {e}")

    device_info = DeviceInfo(
        device_type=device_type,
        device_name=f"{device_type}:{device_index}" if device_type == "cuda" else "cpu",
        device_index=device_index if device_type == "cuda" else None,
        cuda_available=cuda_available,
        cuda_version=cuda_version,
        gpu_name=gpu_name,
        gpu_memory_gb=gpu_memory_gb,
        force_fp32=force_fp32,
    )

    logger.info(
        f"Device configured: {device_info.device_name} "
        f"(CUDA: {cuda_available}, FP32: {force_fp32})"
    )

    if gpu_name:
        logger.info(f"GPU: {gpu_name} ({gpu_memory_gb} GB)")

    return device_info


def ensure_fp32(tensor: torch.Tensor) -> torch.Tensor:
    """
    Ensure tensor is in FP32 format.

    Args:
        tensor: Input tensor

    Returns:
        Tensor in FP32 format
    """
    if tensor.dtype != torch.float32:
        return tensor.float()
    return tensor


def get_optimal_batch_size(
    device_info: DeviceInfo,
    image_size: int = 640,
    base_batch_size: int = 1,
) -> int:
    """
    Calculate optimal batch size based on available memory.

    Args:
        device_info: Device information
        image_size: Input image size
        base_batch_size: Minimum batch size

    Returns:
        Recommended batch size
    """
    if not device_info.is_gpu or device_info.gpu_memory_gb is None:
        return base_batch_size

    # Rough estimate: ~1GB per batch of 640x640 images with YOLOv8
    memory_per_batch_gb = (image_size / 640) ** 2 * 1.0

    # Use 70% of available memory to leave headroom
    available_memory = device_info.gpu_memory_gb * 0.7
    estimated_batch_size = int(available_memory / memory_per_batch_gb)

    return max(base_batch_size, min(estimated_batch_size, 16))
