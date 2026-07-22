"""Cutoff round API endpoints."""

from typing import Optional

from fastapi import APIRouter, Depends, Query, status

from app.middleware.auth_middleware import get_current_user_id
from app.models.common import ErrorResponse, MessageResponse
from app.models.cutoff import (
    CutoffRoundCreateRequest,
    CutoffRoundListResponse,
    CutoffRoundResponse,
    CutoffRoundUpdateRequest,
)
from app.services.cutoff_service import CutoffService

router = APIRouter(prefix="/cutoffs", tags=["Cutoffs"])


# ── List endpoints (public) ─────────────────────────────────────


@router.get(
    "/college/{college_id}",
    response_model=CutoffRoundListResponse,
    summary="List cutoffs for a college",
    description="Returns all cutoff rounds across every course offered at the given college. "
    "Optionally filter by admission year. Rounds are ordered by year descending, then round number ascending.",
    responses={
        404: {"model": ErrorResponse, "description": "No cutoff data found for this college"},
    },
)
async def list_college_cutoffs(
    college_id: str,
    year: Optional[int] = Query(None, ge=2000, le=2100, description="Filter by admission year"),
    limit: int = Query(50, ge=1, le=100, description="Results per page"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    cutoff_service: CutoffService = Depends(lambda: CutoffService()),
):
    rounds, pagination = await cutoff_service.list_by_college(
        college_id=college_id,
        year=year,
        limit=limit,
        offset=offset,
    )

    return CutoffRoundListResponse(
        data=[CutoffRoundResponse(**r) for r in rounds],
        **pagination,
    )


@router.get(
    "/college-course/{college_course_id}",
    response_model=CutoffRoundListResponse,
    summary="List cutoffs for a college+course",
    description="Returns all rounds for a specific college and course combination. "
    "Use this to see round-wise cutoff progression for a particular branch. "
    "Optionally filter by year.",
    responses={
        404: {"model": ErrorResponse, "description": "No cutoff data found"},
    },
)
async def list_college_course_cutoffs(
    college_course_id: str,
    year: Optional[int] = Query(None, ge=2000, le=2100, description="Filter by admission year"),
    limit: int = Query(50, ge=1, le=100, description="Results per page"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    cutoff_service: CutoffService = Depends(lambda: CutoffService()),
):
    rounds, pagination = await cutoff_service.list_by_college_course(
        college_course_id=college_course_id,
        year=year,
        limit=limit,
        offset=offset,
    )

    return CutoffRoundListResponse(
        data=[CutoffRoundResponse(**r) for r in rounds],
        **pagination,
    )


@router.get(
    "/{cutoff_id}",
    response_model=CutoffRoundResponse,
    summary="Get a cutoff round",
    description="Returns full details of a single cutoff round including all category-wise ranks.",
    responses={
        404: {"model": ErrorResponse, "description": "Cutoff round not found"},
    },
)
async def get_cutoff_round(
    cutoff_id: str,
    cutoff_service: CutoffService = Depends(lambda: CutoffService()),
):
    round_data = await cutoff_service.get_cutoff_round(cutoff_id)
    return CutoffRoundResponse(**round_data)


# ── Write endpoints (authenticated, admin-only TODO) ────────────


@router.post(
    "",
    response_model=CutoffRoundResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a cutoff round",
    description="Add a new cutoff round entry. Links to a `college_course_id` "
    "and specifies the round number, name, and rank data. "
    "Requires admin privileges.",
    responses={
        401: {"model": ErrorResponse, "description": "Not authenticated"},
    },
)
async def create_cutoff_round(
    request: CutoffRoundCreateRequest,
    user_id: str = Depends(get_current_user_id),
    cutoff_service: CutoffService = Depends(lambda: CutoffService()),
):
    # TODO: Add admin check
    cutoff = await cutoff_service.create_cutoff_round(
        college_course_id=request.college_course_id,
        year=request.year,
        round_number=request.round_number,
        round_name=request.round_name,
        rank_open=request.rank_open,
        rank_close=request.rank_close,
        rank_open_general=request.rank_open_general,
        rank_close_general=request.rank_close_general,
        rank_open_obc=request.rank_open_obc,
        rank_close_obc=request.rank_close_obc,
        rank_open_sc=request.rank_open_sc,
        rank_close_sc=request.rank_close_sc,
        rank_open_st=request.rank_open_st,
        rank_close_st=request.rank_close_st,
        rank_open_ews=request.rank_open_ews,
        rank_close_ews=request.rank_close_ews,
        source=request.source,
    )
    return CutoffRoundResponse(**cutoff)


@router.patch(
    "/{cutoff_id}",
    response_model=CutoffRoundResponse,
    summary="Update a cutoff round",
    description="Update rank data or source on an existing cutoff round. "
    "Only provided (non-null) fields are updated. Requires admin privileges.",
    responses={
        401: {"model": ErrorResponse, "description": "Not authenticated"},
        404: {"model": ErrorResponse, "description": "Cutoff round not found"},
    },
)
async def update_cutoff_round(
    cutoff_id: str,
    request: CutoffRoundUpdateRequest,
    user_id: str = Depends(get_current_user_id),
    cutoff_service: CutoffService = Depends(lambda: CutoffService()),
):
    # TODO: Add admin check
    updated = await cutoff_service.update_cutoff_round(
        cutoff_id=cutoff_id,
        rank_open=request.rank_open,
        rank_close=request.rank_close,
        rank_open_general=request.rank_open_general,
        rank_close_general=request.rank_close_general,
        rank_open_obc=request.rank_open_obc,
        rank_close_obc=request.rank_close_obc,
        rank_open_sc=request.rank_open_sc,
        rank_close_sc=request.rank_close_sc,
        rank_open_st=request.rank_open_st,
        rank_close_st=request.rank_close_st,
        rank_open_ews=request.rank_open_ews,
        rank_close_ews=request.rank_close_ews,
        source=request.source,
    )
    return CutoffRoundResponse(**updated)


@router.delete(
    "/{cutoff_id}",
    response_model=MessageResponse,
    summary="Delete a cutoff round",
    description="Soft-delete a cutoff round entry. Requires admin privileges.",
    responses={
        401: {"model": ErrorResponse, "description": "Not authenticated"},
        404: {"model": ErrorResponse, "description": "Cutoff round not found"},
    },
)
async def delete_cutoff_round(
    cutoff_id: str,
    user_id: str = Depends(get_current_user_id),
    cutoff_service: CutoffService = Depends(lambda: CutoffService()),
):
    # TODO: Add admin check
    await cutoff_service.delete_cutoff_round(cutoff_id)
    return {"message": "Cutoff round deleted successfully"}
