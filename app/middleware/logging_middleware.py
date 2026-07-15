"""Structured logging middleware."""

from time import time

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from app.core.logging import get_logger

logger = get_logger(__name__)


class LoggingMiddleware(BaseHTTPMiddleware):
    """Log all HTTP requests and responses."""

    async def dispatch(self, request: Request, call_next) -> Response:  # type: ignore
        """Log request and response."""
        start_time = time()
        path = request.url.path
        method = request.method

        # Extract client IP
        client_ip = request.client.host if request.client else "unknown"

        try:
            response = await call_next(request)
            process_time = time() - start_time

            logger.info(
                "http_request",
                method=method,
                path=path,
                status_code=response.status_code,
                duration_ms=int(process_time * 1000),
                client_ip=client_ip,
            )

            return response
        except Exception as exc:
            process_time = time() - start_time
            logger.error(
                "http_request_error",
                method=method,
                path=path,
                error=str(exc),
                duration_ms=int(process_time * 1000),
                client_ip=client_ip,
            )
            raise
