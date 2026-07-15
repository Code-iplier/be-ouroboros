"""Pydantic models for reviews."""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SubmitReviewRequest(BaseModel):
    """Submit a review request."""

    title: str = Field(..., min_length=5, max_length=200, examples=["Great academics"])
    content: str = Field(..., min_length=10, max_length=5000, examples=["Amazing college experience"])
    rating: float = Field(..., ge=1.0, le=5.0, examples=[4.5])
    academics_rating: Optional[float] = Field(None, ge=1.0, le=5.0)
    infrastructure_rating: Optional[float] = Field(None, ge=1.0, le=5.0)
    placement_rating: Optional[float] = Field(None, ge=1.0, le=5.0)
    campus_life_rating: Optional[float] = Field(None, ge=1.0, le=5.0)
    fees_rating: Optional[float] = Field(None, ge=1.0, le=5.0)
    course_id: Optional[str] = Field(None)
    batch_year: Optional[int] = Field(None, ge=1900, le=2100)
    is_anonymous: bool = Field(default=False)

    @field_validator("content")
    @classmethod
    def strip_content(cls, v: str) -> str:
        return v.strip()


class SubmitVerificationRequest(BaseModel):
    """Submit verification document request."""

    document_type: str = Field(..., examples=["ID_Card", "Admit_Card", "Degree_Certificate"])
    document_url: str = Field(..., examples=["https://storage.example.com/docs/123.pdf"])


class ReviewResponse(BaseModel):
    """Review response."""

    id: str = Field(...)
    college_id: str = Field(...)
    user_id: Optional[str] = Field(None)
    is_anonymous: bool = Field(...)
    is_verified: bool = Field(...)
    title: str = Field(...)
    content: str = Field(...)
    rating: float = Field(...)
    academics_rating: Optional[float] = None
    infrastructure_rating: Optional[float] = None
    placement_rating: Optional[float] = None
    campus_life_rating: Optional[float] = None
    fees_rating: Optional[float] = None
    course_id: Optional[str] = None
    batch_year: Optional[int] = None
    helpful_count: int = Field(...)
    status: str = Field(...)
    is_deleted: bool = Field(...)
    created_at: datetime = Field(...)
    updated_at: datetime = Field(...)

    model_config = ConfigDict(from_attributes=True)


class ReviewListResponse(BaseModel):
    """Paginated list of reviews."""

    total: int = Field(...)
    limit: int = Field(...)
    offset: int = Field(...)
    page: int = Field(...)
    total_pages: int = Field(...)
    has_next: bool = Field(...)
    has_prev: bool = Field(...)
    data: list[ReviewResponse] = Field(...)


class VerificationResponse(BaseModel):
    """Verification status response."""

    id: str = Field(...)
    review_id: str = Field(...)
    user_id: str = Field(...)
    document_type: str = Field(...)
    verification_status: str = Field(...)
    verified_by_admin: Optional[str] = None
    verification_date: Optional[datetime] = None
    rejection_reason: Optional[str] = None
    created_at: datetime = Field(...)
    updated_at: datetime = Field(...)

    model_config = ConfigDict(from_attributes=True)
