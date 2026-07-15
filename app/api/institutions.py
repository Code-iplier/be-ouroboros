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
    responses={401: {"model": ErrorResponse}},
)
async def create_institution(
    request: InstitutionCreateRequest,
    user_id: str = Depends(get_current_user_id),
    institution_service: InstitutionService = Depends(lambda: InstitutionService()),
):
    """Create a new institution (admin only)."""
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
        placement_rate=request.placement_rate,
        average_package=request.average_package,
        student_count=request.student_count,
        faculty_count=request.faculty_count,
    )
    return InstitutionResponse(**institution)


@router.get("", response_model=InstitutionListResponse)
async def list_institutions(
    state_id: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    sort_by: str = Query("rank_position"),
    institution_service: InstitutionService = Depends(lambda: InstitutionService()),
):
    """List institutions with filtering and pagination."""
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


@router.get("/{institution_id}", response_model=InstitutionResponse)
async def get_institution(
    institution_id: str,
    institution_service: InstitutionService = Depends(lambda: InstitutionService()),
):
    """Get institution details."""
    institution = await institution_service.get_institution(institution_id)
    return InstitutionResponse(**institution)


@router.put("/{institution_id}", response_model=InstitutionResponse)
async def update_institution(
    institution_id: str,
    request: InstitutionUpdateRequest,
    user_id: str = Depends(get_current_user_id),
    institution_service: InstitutionService = Depends(lambda: InstitutionService()),
):
    """Update institution (admin only)."""
    # TODO: Add admin check
    institution = await institution_service.update_institution(
        institution_id=institution_id,
        name=request.name,
        acronym=request.acronym,
        placement_rate=request.placement_rate,
        average_package=request.average_package,
        student_count=request.student_count,
        faculty_count=request.faculty_count,
    )
    return InstitutionResponse(**institution)


@router.delete("/{institution_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_institution(
    institution_id: str,
    user_id: str = Depends(get_current_user_id),
    institution_service: InstitutionService = Depends(lambda: InstitutionService()),
):
    """Delete institution (admin only)."""
    # TODO: Add admin check
    await institution_service.delete_institution(institution_id)
