"""Training API endpoints (stub for future implementation)."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from app.core.logging import get_logger
from app.ml.training_engine import get_training_engine
from app.schemas.training import (
    DatasetInfo,
    TrainingConfig,
    TrainingResponse,
    TrainingStatus,
)
from app.services.dataset_service import get_dataset_service

logger = get_logger(__name__)

router = APIRouter()


class TrainingTriggerRequest(BaseModel):
    """Request to trigger training."""

    dataset_path: str = Field(..., description="Path to dataset directory")
    config: TrainingConfig = Field(
        default_factory=TrainingConfig,
        description="Training configuration",
    )


class DatasetValidationResponse(BaseModel):
    """Dataset validation result."""

    valid: bool = Field(..., description="Dataset is valid")
    issues: list[str] = Field(default_factory=list, description="Validation issues")
    splits: list[dict] = Field(default_factory=list, description="Split information")


class CLICommandResponse(BaseModel):
    """Response with CLI command for training."""

    command: str = Field(..., description="CLI command to run training")
    message: str = Field(..., description="Explanation")


@router.post(
    "/trigger",
    response_model=TrainingResponse,
    summary="Trigger training job",
    description="Start a new training job with specified configuration.",
)
async def trigger_training(request: TrainingTriggerRequest) -> TrainingResponse:
    """
    Trigger a new training job.

    Note: Training orchestration is not yet implemented.
    This endpoint will raise NotImplementedError.

    Args:
        request: Training configuration

    Returns:
        TrainingResponse with job ID

    Raises:
        HTTPException: Training not implemented
    """
    dataset_path = Path(request.dataset_path)

    if not dataset_path.exists():
        raise HTTPException(status_code=404, detail=f"Dataset not found: {dataset_path}")

    engine = get_training_engine()

    try:
        job_id = engine.start_training(dataset_path, request.config)
        return TrainingResponse(
            job_id=job_id,
            message="Training job started",
            config=request.config,
        )
    except NotImplementedError as e:
        raise HTTPException(
            status_code=501,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Training trigger failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get(
    "/status/{job_id}",
    response_model=TrainingStatus,
    summary="Get training job status",
    description="Get status of a specific training job.",
)
async def get_training_status(job_id: str) -> TrainingStatus:
    """
    Get training job status.

    Args:
        job_id: Training job ID

    Returns:
        TrainingStatus

    Raises:
        HTTPException: Job not found
    """
    engine = get_training_engine()
    status = engine.get_status(job_id)

    if status is None:
        raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")

    return status


@router.get(
    "/jobs",
    response_model=list[TrainingStatus],
    summary="List training jobs",
    description="List all training jobs.",
)
async def list_training_jobs() -> list[TrainingStatus]:
    """
    List all training jobs.

    Returns:
        List of TrainingStatus objects
    """
    engine = get_training_engine()
    return engine.list_jobs()


@router.post(
    "/cancel/{job_id}",
    summary="Cancel training job",
    description="Cancel a running training job.",
)
async def cancel_training(job_id: str) -> dict:
    """
    Cancel a training job.

    Args:
        job_id: Training job ID

    Returns:
        Status message
    """
    engine = get_training_engine()

    if engine.cancel_job(job_id):
        return {"status": "success", "message": f"Job {job_id} cancelled"}
    else:
        raise HTTPException(
            status_code=400,
            detail=f"Cannot cancel job {job_id} (not found or not running)",
        )


@router.get(
    "/datasets",
    response_model=list[DatasetInfo],
    summary="List available datasets",
    description="List all available datasets for training.",
)
async def list_datasets() -> list[DatasetInfo]:
    """
    List available datasets.

    Returns:
        List of DatasetInfo objects
    """
    service = get_dataset_service()
    return service.list_datasets()


@router.get(
    "/datasets/validate",
    response_model=DatasetValidationResponse,
    summary="Validate dataset",
    description="Validate a dataset for training readiness.",
)
async def validate_dataset(
    path: Annotated[str, Query(description="Path to dataset directory")],
) -> DatasetValidationResponse:
    """
    Validate a dataset.

    Args:
        path: Path to dataset directory

    Returns:
        DatasetValidationResponse with validation results
    """
    dataset_path = Path(path)

    if not dataset_path.exists():
        raise HTTPException(status_code=404, detail=f"Dataset not found: {path}")

    service = get_dataset_service()
    result = service.validate_dataset(dataset_path)

    return DatasetValidationResponse(**result)


@router.post(
    "/command",
    response_model=CLICommandResponse,
    summary="Generate training command",
    description="Generate CLI command for training (for manual execution).",
)
async def generate_training_command(
    request: TrainingTriggerRequest,
) -> CLICommandResponse:
    """
    Generate CLI training command.

    This is useful when training orchestration is not available
    and you need to run training manually.

    Args:
        request: Training configuration

    Returns:
        CLICommandResponse with command string
    """
    dataset_path = Path(request.dataset_path)
    data_yaml = dataset_path / "data.yaml"

    if not data_yaml.exists():
        raise HTTPException(
            status_code=404,
            detail=f"data.yaml not found: {data_yaml}",
        )

    engine = get_training_engine()
    command = engine.build_training_command(request.config, data_yaml)

    return CLICommandResponse(
        command=command,
        message=(
            "Training orchestration is not yet implemented. "
            "Run this command manually in your terminal."
        ),
    )
