"""Pydantic models for common responses."""

from typing import Any, Generic, Optional, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class ErrorResponse(BaseModel):
    """Standard error response."""

    success: bool = False
    message: str = Field(...)
    code: str = Field(default="ERROR")
    details: Optional[dict[str, Any]] = None


class SuccessResponse(BaseModel, Generic[T]):
    """Generic success response wrapper."""

    success: bool = True
    message: str = Field(default="Success")
    data: Optional[T] = None


class PaginationMeta(BaseModel):
    """Pagination metadata."""

    total: int = Field(...)
    limit: int = Field(...)
    offset: int = Field(...)
    page: int = Field(...)
    total_pages: int = Field(...)
    has_next: bool = Field(...)
    has_prev: bool = Field(...)


class HealthCheckResponse(BaseModel):
    """Health check response."""

    status: str = Field(default="healthy", examples=["healthy", "degraded"])
    version: str = Field(...)
    database: str = Field(default="connected", examples=["connected", "disconnected"])
    timestamp: str = Field(...)
