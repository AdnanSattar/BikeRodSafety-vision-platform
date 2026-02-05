"""Training engine for YOLOv8 model training (stub for future implementation)."""

import uuid
from datetime import datetime
from pathlib import Path
from typing import Callable

from app.core.config import settings
from app.core.logging import get_logger
from app.schemas.training import (
    DatasetInfo,
    TrainingConfig,
    TrainingMetrics,
    TrainingStatus,
)

logger = get_logger(__name__)


class TrainingEngine:
    """
    Engine for managing YOLOv8 training jobs.

    This is a stub implementation that provides the interface
    for future training orchestration.
    """

    def __init__(self) -> None:
        """Initialize training engine."""
        self._active_jobs: dict[str, TrainingStatus] = {}
        self._callbacks: dict[str, list[Callable[[TrainingStatus], None]]] = {}

    def start_training(
        self,
        dataset_path: Path,
        config: TrainingConfig,
    ) -> str:
        """
        Start a new training job.

        Args:
            dataset_path: Path to dataset directory with data.yaml
            config: Training configuration

        Returns:
            Job ID for tracking

        Raises:
            NotImplementedError: Training not yet implemented
        """
        job_id = str(uuid.uuid4())[:8]

        # Validate dataset exists
        data_yaml = dataset_path / "data.yaml"
        if not data_yaml.exists():
            raise FileNotFoundError(f"Dataset not found: {data_yaml}")

        # Create initial status
        status = TrainingStatus(
            job_id=job_id,
            status="pending",
            progress=0.0,
            current_epoch=0,
            total_epochs=config.epochs,
            started_at=datetime.now(),
        )

        self._active_jobs[job_id] = status

        logger.info(f"Training job created: {job_id}")
        logger.warning(
            "Training execution not yet implemented. "
            "This stub creates a job record only."
        )

        # TODO: Implement actual training logic
        # 1. Spawn background process/thread
        # 2. Use ultralytics YOLO.train() with config
        # 3. Stream metrics via callbacks
        # 4. Save best weights to model registry

        raise NotImplementedError(
            "Training orchestration is not yet implemented. "
            "Use CLI training scripts for now: train.ps1 or train.sh"
        )

    def get_status(self, job_id: str) -> TrainingStatus | None:
        """
        Get status of a training job.

        Args:
            job_id: Training job ID

        Returns:
            TrainingStatus or None if not found
        """
        return self._active_jobs.get(job_id)

    def list_jobs(self) -> list[TrainingStatus]:
        """
        List all training jobs.

        Returns:
            List of TrainingStatus objects
        """
        return list(self._active_jobs.values())

    def cancel_job(self, job_id: str) -> bool:
        """
        Cancel a running training job.

        Args:
            job_id: Training job ID

        Returns:
            True if cancelled, False if not found or not cancellable
        """
        status = self._active_jobs.get(job_id)
        if status is None:
            return False

        if status.status not in ("pending", "running"):
            return False

        status.status = "cancelled"
        status.completed_at = datetime.now()

        logger.info(f"Training job cancelled: {job_id}")
        return True

    def register_callback(
        self,
        job_id: str,
        callback: Callable[[TrainingStatus], None],
    ) -> None:
        """
        Register a callback for training status updates.

        Args:
            job_id: Training job ID
            callback: Function to call on status updates
        """
        if job_id not in self._callbacks:
            self._callbacks[job_id] = []
        self._callbacks[job_id].append(callback)

    def _notify_callbacks(self, job_id: str, status: TrainingStatus) -> None:
        """Notify registered callbacks of status update."""
        callbacks = self._callbacks.get(job_id, [])
        for callback in callbacks:
            try:
                callback(status)
            except Exception as e:
                logger.error(f"Callback error for job {job_id}: {e}")

    @staticmethod
    def get_dataset_info(dataset_path: Path) -> DatasetInfo:
        """
        Get information about a dataset.

        Args:
            dataset_path: Path to dataset directory

        Returns:
            DatasetInfo object
        """
        import yaml

        data_yaml = dataset_path / "data.yaml"
        if not data_yaml.exists():
            raise FileNotFoundError(f"Dataset not found: {data_yaml}")

        with open(data_yaml) as f:
            data = yaml.safe_load(f)

        # Count images
        train_dir = dataset_path / "images" / "train"
        val_dir = dataset_path / "images" / "val"

        train_count = len(list(train_dir.glob("*"))) if train_dir.exists() else 0
        val_count = len(list(val_dir.glob("*"))) if val_dir.exists() else 0

        return DatasetInfo(
            name=dataset_path.name,
            train_images=train_count,
            val_images=val_count,
            classes=data.get("names", []),
            data_yaml_path=str(data_yaml),
        )

    @staticmethod
    def build_training_command(
        config: TrainingConfig,
        data_yaml: Path,
    ) -> str:
        """
        Build YOLO training command for reference.

        Args:
            config: Training configuration
            data_yaml: Path to data.yaml

        Returns:
            CLI command string
        """
        cmd_parts = [
            "yolo detect train",
            f"model={config.model_base}.pt",
            f"data={data_yaml}",
            f"imgsz={config.image_size}",
            f"epochs={config.epochs}",
            f"batch={config.batch_size}",
            f"optimizer={config.optimizer}",
            f"lr0={config.learning_rate}",
            f"cos_lr={config.cos_lr}",
            f"mosaic={config.mosaic}",
            f"mixup={config.mixup}",
            f"patience={config.patience}",
            f"amp={config.amp}",
        ]

        if config.experiment_name:
            cmd_parts.append(f"name={config.experiment_name}")

        return " \\\n  ".join(cmd_parts)


# Global training engine instance
_training_engine: TrainingEngine | None = None


def get_training_engine() -> TrainingEngine:
    """Get the global training engine instance."""
    global _training_engine
    if _training_engine is None:
        _training_engine = TrainingEngine()
    return _training_engine
