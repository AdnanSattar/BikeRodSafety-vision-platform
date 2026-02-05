"""Dataset management service (stub for future implementation)."""

from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import yaml

from app.core.config import settings
from app.core.logging import get_logger
from app.schemas.training import DatasetInfo

logger = get_logger(__name__)


@dataclass
class DatasetSplit:
    """Information about a dataset split."""

    name: Literal["train", "val", "test"]
    images_dir: Path
    labels_dir: Path
    image_count: int
    label_count: int

    @property
    def is_valid(self) -> bool:
        """Check if split directories exist and have matching counts."""
        return (
            self.images_dir.exists()
            and self.labels_dir.exists()
            and self.image_count == self.label_count
        )


class DatasetService:
    """
    Service for managing datasets.

    This is a stub implementation that provides the interface
    for future dataset management features.
    """

    def __init__(self, datasets_dir: Path | None = None) -> None:
        """
        Initialize dataset service.

        Args:
            datasets_dir: Base directory for datasets
        """
        self._datasets_dir = datasets_dir or Path("../ml-assets/datasets")

    def list_datasets(self) -> list[DatasetInfo]:
        """
        List all available datasets.

        Returns:
            List of DatasetInfo objects
        """
        datasets = []

        if not self._datasets_dir.exists():
            return datasets

        for path in self._datasets_dir.iterdir():
            if path.is_dir():
                data_yaml = path / "data.yaml"
                if data_yaml.exists():
                    try:
                        info = self.get_dataset_info(path)
                        datasets.append(info)
                    except Exception as e:
                        logger.warning(f"Failed to read dataset {path}: {e}")

        return datasets

    def get_dataset_info(self, dataset_path: Path | str) -> DatasetInfo:
        """
        Get detailed information about a dataset.

        Args:
            dataset_path: Path to dataset directory

        Returns:
            DatasetInfo object

        Raises:
            FileNotFoundError: If data.yaml not found
        """
        dataset_path = Path(dataset_path)
        data_yaml = dataset_path / "data.yaml"

        if not data_yaml.exists():
            raise FileNotFoundError(f"Dataset not found: {data_yaml}")

        with open(data_yaml) as f:
            data = yaml.safe_load(f)

        # Count images in train and val splits
        train_dir = dataset_path / "images" / "train"
        val_dir = dataset_path / "images" / "val"

        train_count = self._count_images(train_dir)
        val_count = self._count_images(val_dir)

        # Get class names
        classes = data.get("names", [])
        if isinstance(classes, dict):
            classes = list(classes.values())

        return DatasetInfo(
            name=dataset_path.name,
            train_images=train_count,
            val_images=val_count,
            classes=classes,
            data_yaml_path=str(data_yaml),
        )

    def get_splits(self, dataset_path: Path | str) -> list[DatasetSplit]:
        """
        Get information about dataset splits.

        Args:
            dataset_path: Path to dataset directory

        Returns:
            List of DatasetSplit objects
        """
        dataset_path = Path(dataset_path)
        splits = []

        for split_name in ["train", "val", "test"]:
            images_dir = dataset_path / "images" / split_name
            labels_dir = dataset_path / "labels" / split_name

            if images_dir.exists():
                image_count = self._count_images(images_dir)
                label_count = self._count_labels(labels_dir)

                splits.append(
                    DatasetSplit(
                        name=split_name,
                        images_dir=images_dir,
                        labels_dir=labels_dir,
                        image_count=image_count,
                        label_count=label_count,
                    )
                )

        return splits

    def validate_dataset(self, dataset_path: Path | str) -> dict:
        """
        Validate dataset structure and integrity.

        Args:
            dataset_path: Path to dataset directory

        Returns:
            Validation result dict with issues found
        """
        dataset_path = Path(dataset_path)
        issues: list[str] = []

        # Check data.yaml exists
        data_yaml = dataset_path / "data.yaml"
        if not data_yaml.exists():
            issues.append("Missing data.yaml")
            return {"valid": False, "issues": issues}

        # Parse data.yaml
        try:
            with open(data_yaml) as f:
                data = yaml.safe_load(f)
        except Exception as e:
            issues.append(f"Invalid data.yaml: {e}")
            return {"valid": False, "issues": issues}

        # Check required fields
        if "names" not in data:
            issues.append("data.yaml missing 'names' field")

        # Check splits
        splits = self.get_splits(dataset_path)

        if not any(s.name == "train" for s in splits):
            issues.append("Missing train split")

        for split in splits:
            if not split.is_valid:
                if split.image_count != split.label_count:
                    issues.append(
                        f"{split.name}: image count ({split.image_count}) "
                        f"!= label count ({split.label_count})"
                    )

        return {
            "valid": len(issues) == 0,
            "issues": issues,
            "splits": [
                {
                    "name": s.name,
                    "images": s.image_count,
                    "labels": s.label_count,
                    "valid": s.is_valid,
                }
                for s in splits
            ],
        }

    def _count_images(self, directory: Path) -> int:
        """Count image files in directory."""
        if not directory.exists():
            return 0

        image_extensions = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
        count = 0

        for file in directory.iterdir():
            if file.is_file() and file.suffix.lower() in image_extensions:
                count += 1

        return count

    def _count_labels(self, directory: Path) -> int:
        """Count label files in directory."""
        if not directory.exists():
            return 0

        return len(list(directory.glob("*.txt")))

    def create_data_yaml(
        self,
        dataset_path: Path,
        class_names: list[str],
        train_path: str = "images/train",
        val_path: str = "images/val",
    ) -> Path:
        """
        Create data.yaml for a dataset.

        Args:
            dataset_path: Path to dataset directory
            class_names: List of class names
            train_path: Relative path to training images
            val_path: Relative path to validation images

        Returns:
            Path to created data.yaml
        """
        dataset_path = Path(dataset_path)
        data_yaml = dataset_path / "data.yaml"

        data = {
            "path": str(dataset_path.absolute()),
            "train": train_path,
            "val": val_path,
            "names": {i: name for i, name in enumerate(class_names)},
        }

        with open(data_yaml, "w") as f:
            yaml.dump(data, f, default_flow_style=False)

        logger.info(f"Created data.yaml: {data_yaml}")
        return data_yaml


# Global dataset service instance
_dataset_service: DatasetService | None = None


def get_dataset_service() -> DatasetService:
    """Get the global dataset service instance."""
    global _dataset_service
    if _dataset_service is None:
        _dataset_service = DatasetService()
    return _dataset_service
