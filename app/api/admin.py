"""Admin API endpoints."""

from fastapi import APIRouter, Depends, Query, status

from app.middleware.auth_middleware import get_current_user_id
from app.models.common import MessageResponse
from app.models.review import VerificationResponse
from app.services.admin_service import AdminService

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/verifications", status_code=status.HTTP_200_OK)
async def list_pending_verifications(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    admin_id: str = Depends(get_current_user_id),
    admin_service: AdminService = Depends(lambda: AdminService()),
):
    """List pending verification documents (admin only)."""
    # TODO: Add admin check
    verifications, pagination = await admin_service.list_pending_verifications(
        limit=limit,
        offset=offset,
    )

    return {
        "data": [VerificationResponse(**ver) for ver in verifications],
        **pagination,
    }


@router.patch("/verifications/{verification_id}/approve", response_model=VerificationResponse)
async def approve_verification(
    verification_id: str,
    admin_id: str = Depends(get_current_user_id),
    admin_service: AdminService = Depends(lambda: AdminService()),
):
    """Approve a verification document (admin only)."""
    # TODO: Add admin check
    verification = await admin_service.approve_verification(verification_id, admin_id)
    return VerificationResponse(**verification)


@router.patch("/verifications/{verification_id}/reject", response_model=VerificationResponse)
async def reject_verification(
    verification_id: str,
    reason: str = Query(..., min_length=10),
    admin_id: str = Depends(get_current_user_id),
    admin_service: AdminService = Depends(lambda: AdminService()),
):
    """Reject a verification document (admin only)."""
    # TODO: Add admin check
    verification = await admin_service.reject_verification(verification_id, admin_id, reason)
    return VerificationResponse(**verification)
