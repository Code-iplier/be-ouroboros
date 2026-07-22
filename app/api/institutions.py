"""Institution API endpoints."""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.middleware.auth_middleware import get_current_user_id
from app.models.common import ErrorResponse
from app.models.institution import (
    InstitutionCreateRequest,
    InstitutionListResponse,
    InstitutionResponse,
    InstitutionUpdateRequest,
)
from app.services.institution_service import InstitutionService

router = APIRouter(prefix="/institutions", tags=["Institutions"])


@router.post(
    "",
    response_model=InstitutionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new institution",
    description="Add a new engineering college to the database. Requires admin privileges.",
    responses={
        401: {"model": ErrorResponse, "description": "Not authenticated"},
    },
)
async def create_institution(
    request: InstitutionCreateRequest,
    user_id: str = Depends(get_current_user_id),
    institution_service: InstitutionService = Depends(lambda: InstitutionService()),
):
    # TODO: Add admin check
    institution = await institution_service.create_institution(
        name=request.name,
        state_id=request.state_id,
        district=request.district,
        city=request.city,
        established_year=request.established_year,
        college_type=request.college_type,
        acronym=request.acronym,
        website=request.website,
        affiliation=request.affiliation,
        university_name=request.university_name,
        placement_rate=request.placement_rate,
        average_package=request.average_package,
        student_count=request.student_count,
        faculty_count=request.faculty_count,
    )
    return InstitutionResponse(**institution)


@router.get(
    "",
    response_model=InstitutionListResponse,
    summary="List institutions",
    description="List and filter engineering colleges. "
    "Provide `state_id` to filter by state, or `search` for a text search across name and acronym. "
    "Results are paginated and sortable.",
    responses={
        400: {"model": ErrorResponse, "description": "Provide either state_id or search parameter"},
    },
)
async def list_institutions(
    state_id: Optional[str] = Query(None, description="Filter by state UUID"),
    search: Optional[str] = Query(None, description="Search by name or acronym"),
    limit: int = Query(50, ge=1, le=100, description="Results per page"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    sort_by: str = Query(
        "rank_position", description="Sort field: rank_position, avg_rating, placement_rate, established_year"
    ),
    institution_service: InstitutionService = Depends(lambda: InstitutionService()),
):
    if search:
        institutions, pagination = await institution_service.search_institutions(
            query=search,
            limit=limit,
            offset=offset,
        )
    elif state_id:
        institutions, pagination = await institution_service.list_by_state(
            state_id=state_id,
            limit=limit,
            offset=offset,
            sort_by=sort_by,
        )
    else:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            "Provide either state_id or search parameter",
        )

    return InstitutionListResponse(
        data=[InstitutionResponse(**inst) for inst in institutions],
        **pagination,
    )


@router.get(
    "/{institution_id}",
    response_model=InstitutionResponse,
    summary="Get institution details",
    description="Returns full details of a single institution including rankings, statistics, and metadata.",
    responses={
        404: {"model": ErrorResponse, "description": "Institution not found"},
    },
)
async def get_institution(
    institution_id: str,
    institution_service: InstitutionService = Depends(lambda: InstitutionService()),
):
    institution = await institution_service.get_institution(institution_id)
    return InstitutionResponse(**institution)


@router.put(
    "/{institution_id}",
    response_model=InstitutionResponse,
    summary="Update an institution",
    description="Update fields on an existing institution. Only provided (non-null) fields are updated. Requires admin privileges.",
    responses={
        401: {"model": ErrorResponse, "description": "Not authenticated"},
        404: {"model": ErrorResponse, "description": "Institution not found"},
    },
)
async def update_institution(
    institution_id: str,
    request: InstitutionUpdateRequest,
    user_id: str = Depends(get_current_user_id),
    institution_service: InstitutionService = Depends(lambda: InstitutionService()),
):
    # TODO: Add admin check
    institution = await institution_service.update_institution(
        institution_id=institution_id,
        name=request.name,
        acronym=request.acronym,
        university_name=request.university_name,
        placement_rate=request.placement_rate,
        average_package=request.average_package,
        student_count=request.student_count,
        faculty_count=request.faculty_count,
    )
    return InstitutionResponse(**institution)


@router.delete(
    "/{institution_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an institution",
    description="Soft-delete an institution (sets `is_active = false`). "
    "The record is preserved for data integrity. Requires admin privileges.",
    responses={
        401: {"model": ErrorResponse, "description": "Not authenticated"},
        404: {"model": ErrorResponse, "description": "Institution not found"},
    },
)
async def delete_institution(
    institution_id: str,
    user_id: str = Depends(get_current_user_id),
    institution_service: InstitutionService = Depends(lambda: InstitutionService()),
):
    # TODO: Add admin check
    await institution_service.delete_institution(institution_id)
