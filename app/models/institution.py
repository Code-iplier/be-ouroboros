"""Pydantic models for institutions."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class InstitutionCreateRequest(BaseModel):
    """Create institution request."""

    name: str = Field(..., min_length=1, max_length=255, examples=["IIT Bombay"])
    acronym: Optional[str] = Field(None, max_length=50, examples=["IIT-B"])
    state_id: str = Field(..., examples=["s1"])
    district: str = Field(..., examples=["Mumbai"])
    city: str = Field(..., examples=["Mumbai"])
    established_year: int = Field(..., examples=[1958])
    website: Optional[str] = Field(None, examples=["https://www.iitb.ac.in"])
    college_type: str = Field(..., examples=["Government"])
    affiliation: Optional[str] = Field(None, examples=["Deemed University"])
    university_name: Optional[str] = Field(None, max_length=255, examples=["Indian Institute of Technology Bombay"])
    placement_rate: Optional[float] = Field(None, examples=[95.5])
    average_package: Optional[float] = Field(None, examples=[18.5])
    student_count: Optional[int] = Field(None, examples=[5000])
    faculty_count: Optional[int] = Field(None, examples=[400])


class InstitutionUpdateRequest(BaseModel):
    """Update institution request."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    acronym: Optional[str] = Field(None, max_length=50)
    university_name: Optional[str] = Field(None, max_length=255)
    placement_rate: Optional[float] = Field(None)
    average_package: Optional[float] = Field(None)
    student_count: Optional[int] = Field(None)
    faculty_count: Optional[int] = Field(None)


class InstitutionResponse(BaseModel):
    """Institution response."""

    id: str = Field(..., examples=["inst-uuid"])
    name: str = Field(...)
    acronym: Optional[str] = None
    state_id: str = Field(...)
    district: str = Field(...)
    city: str = Field(...)
    established_year: int = Field(...)
    website: Optional[str] = None
    ranking_score: float = Field(...)
    rank_position: int = Field(...)
    college_type: str = Field(...)
    affiliation: Optional[str] = None
    university_name: Optional[str] = None
    placement_rate: Optional[float] = None
    average_package: Optional[float] = None
    student_count: Optional[int] = None
    faculty_count: Optional[int] = None
    course_count: int = Field(...)
    review_count: int = Field(...)
    verified_review_count: int = Field(...)
    avg_rating: float = Field(...)
    is_active: bool = Field(...)
    created_at: datetime = Field(...)
    updated_at: datetime = Field(...)

    model_config = ConfigDict(from_attributes=True)


class InstitutionListResponse(BaseModel):
    """Paginated list of institutions."""

    total: int = Field(...)
    limit: int = Field(...)
    offset: int = Field(...)
    page: int = Field(...)
    total_pages: int = Field(...)
    has_next: bool = Field(...)
    has_prev: bool = Field(...)
    data: list[InstitutionResponse] = Field(...)
