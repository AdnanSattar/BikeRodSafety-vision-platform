"""API v1 module."""

from fastapi import APIRouter

from app.api.v1.health import router as health_router
from app.api.v1.inference import router as inference_router
from app.api.v1.training import router as training_router

router = APIRouter(prefix="/v1")

router.include_router(health_router, tags=["health"])
router.include_router(inference_router, prefix="/inference", tags=["inference"])
router.include_router(training_router, prefix="/training", tags=["training"])

__all__ = ["router"]
