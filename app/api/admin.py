"""Admin API endpoints."""

from fastapi import APIRouter, Depends, Query, status

from app.middleware.auth_middleware import get_current_user_id
from app.models.common import ErrorResponse, MessageResponse
from app.models.review import VerificationResponse
from app.services.admin_service import AdminService

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get(
    "/verifications",
    status_code=status.HTTP_200_OK,
    summary="List pending verifications",
    description="Returns a paginated list of review verification documents that are "
    "awaiting admin approval. Each entry includes the document type, submission date, "
    "and associated review ID.",
    responses={
        401: {"model": ErrorResponse, "description": "Not authenticated"},
    },
)
async def list_pending_verifications(
    limit: int = Query(50, ge=1, le=100, description="Results per page"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    admin_id: str = Depends(get_current_user_id),
    admin_service: AdminService = Depends(lambda: AdminService()),
):
    # TODO: Add admin check
    verifications, pagination = await admin_service.list_pending_verifications(
        limit=limit,
        offset=offset,
    )

    return {
        "data": [VerificationResponse(**ver) for ver in verifications],
        **pagination,
    }


@router.patch(
    "/verifications/{verification_id}/approve",
    response_model=VerificationResponse,
    summary="Approve a verification",
    description="Approve a submitted verification document. This marks the associated review "
    "as verified (`is_verified = true`). Only pending verifications can be approved.",
    responses={
        400: {"model": ErrorResponse, "description": "Verification is not in pending status"},
        401: {"model": ErrorResponse, "description": "Not authenticated"},
        404: {"model": ErrorResponse, "description": "Verification not found"},
    },
)
async def approve_verification(
    verification_id: str,
    admin_id: str = Depends(get_current_user_id),
    admin_service: AdminService = Depends(lambda: AdminService()),
):
    # TODO: Add admin check
    verification = await admin_service.approve_verification(verification_id, admin_id)
    return VerificationResponse(**verification)


@router.patch(
    "/verifications/{verification_id}/reject",
    response_model=VerificationResponse,
    summary="Reject a verification",
    description="Reject a submitted verification document with a reason (minimum 10 characters). "
    "Only pending verifications can be rejected.",
    responses={
        400: {"model": ErrorResponse, "description": "Verification is not in pending status"},
        401: {"model": ErrorResponse, "description": "Not authenticated"},
        404: {"model": ErrorResponse, "description": "Verification not found"},
    },
)
async def reject_verification(
    verification_id: str,
    reason: str = Query(..., min_length=10, description="Rejection reason (min 10 characters)"),
    admin_id: str = Depends(get_current_user_id),
    admin_service: AdminService = Depends(lambda: AdminService()),
):
    # TODO: Add admin check
    verification = await admin_service.reject_verification(verification_id, admin_id, reason)
    return VerificationResponse(**verification)
