"""Health check and status endpoints."""

from datetime import datetime

from fastapi import APIRouter

from app.config import APP_VERSION
from app.models.common import HealthCheckResponse

router = APIRouter(tags=["Health"])


@router.get("/health", response_model=HealthCheckResponse)
async def health_check():
    """Health check endpoint."""
    return HealthCheckResponse(
        status="healthy",
        version=APP_VERSION,
        database="connected",
        timestamp=datetime.utcnow().isoformat(),
    )
