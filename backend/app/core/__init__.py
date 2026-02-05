"""Core module - configuration, logging, and device management."""

from app.core.config import settings
from app.core.device import get_device, DeviceInfo

__all__ = ["settings", "get_device", "DeviceInfo"]
