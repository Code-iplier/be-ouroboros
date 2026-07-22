"""Pydantic models for JEE Main cutoff rounds."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

# ── Requests ─────────────────────────────────────────────────────


class CutoffRoundCreateRequest(BaseModel):
    """Create a cutoff round entry."""

    college_course_id: str = Field(..., examples=["cc-uuid"])
    year: int = Field(..., ge=2000, le=2100, examples=[2025])
    round_number: int = Field(..., ge=1, le=20, examples=[1])
    round_name: str = Field(..., min_length=1, max_length=50, examples=["Round 1"])
    rank_open: Optional[int] = Field(None, ge=0, examples=[150])
    rank_close: Optional[int] = Field(None, ge=0, examples=[500])
    rank_open_general: Optional[int] = Field(None, ge=0)
    rank_close_general: Optional[int] = Field(None, ge=0)
    rank_open_obc: Optional[int] = Field(None, ge=0)
    rank_close_obc: Optional[int] = Field(None, ge=0)
    rank_open_sc: Optional[int] = Field(None, ge=0)
    rank_close_sc: Optional[int] = Field(None, ge=0)
    rank_open_st: Optional[int] = Field(None, ge=0)
    rank_close_st: Optional[int] = Field(None, ge=0)
    rank_open_ews: Optional[int] = Field(None, ge=0)
    rank_close_ews: Optional[int] = Field(None, ge=0)
    source: Optional[str] = Field(None, max_length=100, examples=["JoSAA"])


class CutoffRoundUpdateRequest(BaseModel):
    """Update a cutoff round entry."""

    rank_open: Optional[int] = Field(None, ge=0)
    rank_close: Optional[int] = Field(None, ge=0)
    rank_open_general: Optional[int] = Field(None, ge=0)
    rank_close_general: Optional[int] = Field(None, ge=0)
    rank_open_obc: Optional[int] = Field(None, ge=0)
    rank_close_obc: Optional[int] = Field(None, ge=0)
    rank_open_sc: Optional[int] = Field(None, ge=0)
    rank_close_sc: Optional[int] = Field(None, ge=0)
    rank_open_st: Optional[int] = Field(None, ge=0)
    rank_close_st: Optional[int] = Field(None, ge=0)
    rank_open_ews: Optional[int] = Field(None, ge=0)
    rank_close_ews: Optional[int] = Field(None, ge=0)
    source: Optional[str] = Field(None, max_length=100)


# ── Responses ────────────────────────────────────────────────────


class CutoffRoundResponse(BaseModel):
    """Single cutoff round response."""

    id: str = Field(...)
    college_course_id: str = Field(...)
    year: int = Field(...)
    round_number: int = Field(...)
    round_name: str = Field(...)
    rank_open: Optional[int] = None
    rank_close: Optional[int] = None
    rank_open_general: Optional[int] = None
    rank_close_general: Optional[int] = None
    rank_open_obc: Optional[int] = None
    rank_close_obc: Optional[int] = None
    rank_open_sc: Optional[int] = None
    rank_close_sc: Optional[int] = None
    rank_open_st: Optional[int] = None
    rank_close_st: Optional[int] = None
    rank_open_ews: Optional[int] = None
    rank_close_ews: Optional[int] = None
    source: Optional[str] = None
    last_verified_at: Optional[datetime] = None
    is_active: bool = Field(...)
    created_at: datetime = Field(...)
    updated_at: datetime = Field(...)

    model_config = ConfigDict(from_attributes=True)


class CutoffRoundListResponse(BaseModel):
    """Paginated list of cutoff rounds."""

    total: int = Field(...)
    limit: int = Field(...)
    offset: int = Field(...)
    page: int = Field(...)
    total_pages: int = Field(...)
    has_next: bool = Field(...)
    has_prev: bool = Field(...)
    data: list[CutoffRoundResponse] = Field(...)
