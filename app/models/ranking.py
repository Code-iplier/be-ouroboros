"""Pydantic models for institution rankings."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

# ── Requests ─────────────────────────────────────────────────────


class RankingCreateRequest(BaseModel):
    """Create a ranking entry for an institution."""

    institution_id: str = Field(..., examples=["inst-uuid"])
    year: int = Field(..., ge=2000, le=2100, examples=[2025])
    nirf_ranking: Optional[int] = Field(None, ge=0, examples=[50])
    qs_world_ranking: Optional[int] = Field(None, ge=0, examples=[300])
    toi_ranking: Optional[int] = Field(None, ge=0, examples=[100])


class RankingUpdateRequest(BaseModel):
    """Update a ranking entry."""

    nirf_ranking: Optional[int] = Field(None, ge=0)
    qs_world_ranking: Optional[int] = Field(None, ge=0)
    toi_ranking: Optional[int] = Field(None, ge=0)


# ── Responses ────────────────────────────────────────────────────


class RankingResponse(BaseModel):
    """Single ranking entry response."""

    id: str = Field(...)
    institution_id: str = Field(...)
    year: int = Field(...)
    nirf_ranking: Optional[int] = None
    qs_world_ranking: Optional[int] = None
    toi_ranking: Optional[int] = None
    is_active: bool = Field(...)
    created_at: datetime = Field(...)
    updated_at: datetime = Field(...)

    model_config = ConfigDict(from_attributes=True)


class RankingListResponse(BaseModel):
    """Paginated list of ranking entries."""

    total: int = Field(...)
    limit: int = Field(...)
    offset: int = Field(...)
    page: int = Field(...)
    total_pages: int = Field(...)
    has_next: bool = Field(...)
    has_prev: bool = Field(...)
    data: list[RankingResponse] = Field(...)
