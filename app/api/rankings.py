"""Ranking API endpoints."""

from typing import Optional

from fastapi import APIRouter, Depends, Query, status

from app.middleware.auth_middleware import get_current_user_id
from app.models.common import ErrorResponse, MessageResponse
from app.models.ranking import (
    RankingCreateRequest,
    RankingListResponse,
    RankingResponse,
    RankingUpdateRequest,
)
from app.services.ranking_service import RankingService

router = APIRouter(prefix="/rankings", tags=["Rankings"])


@router.get(
    "/institution/{institution_id}",
    response_model=RankingListResponse,
    summary="List rankings for an institution",
    description="Returns all ranking entries (NIRF, QS World, TOI) for a given institution. "
    "Optionally filter by year. Results are ordered by year descending.",
    responses={
        404: {"model": ErrorResponse, "description": "No ranking data found for this institution"},
    },
)
async def list_institution_rankings(
    institution_id: str,
    year: Optional[int] = Query(None, ge=2000, le=2100, description="Filter by ranking year"),
    limit: int = Query(50, ge=1, le=100, description="Results per page"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    ranking_service: RankingService = Depends(lambda: RankingService()),
):
    rankings, pagination = await ranking_service.list_by_institution(
        institution_id=institution_id,
        year=year,
        limit=limit,
        offset=offset,
    )

    return RankingListResponse(
        data=[RankingResponse(**r) for r in rankings],
        **pagination,
    )


@router.get(
    "/{ranking_id}",
    response_model=RankingResponse,
    summary="Get a ranking entry",
    description="Returns full details of a single ranking entry.",
    responses={
        404: {"model": ErrorResponse, "description": "Ranking entry not found"},
    },
)
async def get_ranking(
    ranking_id: str,
    ranking_service: RankingService = Depends(lambda: RankingService()),
):
    ranking = await ranking_service.get_ranking(ranking_id)
    return RankingResponse(**ranking)


@router.post(
    "",
    response_model=RankingResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a ranking entry",
    description="Add a new ranking entry for an institution and year. "
    "At least one ranking (NIRF, QS World, or TOI) should be provided. "
    "Requires admin privileges.",
    responses={
        401: {"model": ErrorResponse, "description": "Not authenticated"},
    },
)
async def create_ranking(
    request: RankingCreateRequest,
    user_id: str = Depends(get_current_user_id),
    ranking_service: RankingService = Depends(lambda: RankingService()),
):
    # TODO: Add admin check
    ranking = await ranking_service.create_ranking(
        institution_id=request.institution_id,
        year=request.year,
        nirf_ranking=request.nirf_ranking,
        qs_world_ranking=request.qs_world_ranking,
        toi_ranking=request.toi_ranking,
    )
    return RankingResponse(**ranking)


@router.patch(
    "/{ranking_id}",
    response_model=RankingResponse,
    summary="Update a ranking entry",
    description="Update one or more ranking fields on an existing entry. "
    "Only provided (non-null) fields are updated. Requires admin privileges.",
    responses={
        401: {"model": ErrorResponse, "description": "Not authenticated"},
        404: {"model": ErrorResponse, "description": "Ranking entry not found"},
    },
)
async def update_ranking(
    ranking_id: str,
    request: RankingUpdateRequest,
    user_id: str = Depends(get_current_user_id),
    ranking_service: RankingService = Depends(lambda: RankingService()),
):
    # TODO: Add admin check
    updated = await ranking_service.update_ranking(
        ranking_id=ranking_id,
        nirf_ranking=request.nirf_ranking,
        qs_world_ranking=request.qs_world_ranking,
        toi_ranking=request.toi_ranking,
    )
    return RankingResponse(**updated)


@router.delete(
    "/{ranking_id}",
    response_model=MessageResponse,
    summary="Delete a ranking entry",
    description="Soft-delete a ranking entry. Requires admin privileges.",
    responses={
        401: {"model": ErrorResponse, "description": "Not authenticated"},
        404: {"model": ErrorResponse, "description": "Ranking entry not found"},
    },
)
async def delete_ranking(
    ranking_id: str,
    user_id: str = Depends(get_current_user_id),
    ranking_service: RankingService = Depends(lambda: RankingService()),
):
    # TODO: Add admin check
    await ranking_service.delete_ranking(ranking_id)
    return {"message": "Ranking entry deleted successfully"}
