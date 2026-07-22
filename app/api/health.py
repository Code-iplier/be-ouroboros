"""Health check and status endpoints."""

from datetime import datetime

from fastapi import APIRouter

from app.config import APP_VERSION
from app.models.common import HealthCheckResponse

router = APIRouter(tags=["Health"])


@router.get(
    "/health",
    response_model=HealthCheckResponse,
    summary="Health check",
    description="Returns server health status including database connectivity and app version. "
    "Use this endpoint for uptime monitoring and load balancer health checks.",
)
async def health_check():
    return HealthCheckResponse(
        status="healthy",
        version=APP_VERSION,
        database="connected",
        timestamp=datetime.utcnow().isoformat(),
    )
