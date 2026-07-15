"""Admin service for verification management."""

from typing import Any, Dict, Optional, Tuple

from fastapi import HTTPException, status

from app.core.database import get_pool
from app.core.logging import get_logger
from app.repositories.review_repo import ReviewRepository
from app.repositories.verification_repo import VerificationRepository

logger = get_logger(__name__)


class AdminService:
    """Admin business logic."""

    def __init__(
        self,
        verification_repo: Optional[VerificationRepository] = None,
        review_repo: Optional[ReviewRepository] = None,
    ) -> None:
        self._verification_repo = verification_repo
        self._review_repo = review_repo

    @property
    def verification_repo(self) -> VerificationRepository:
        if self._verification_repo is None:
            self._verification_repo = VerificationRepository(get_pool())
        return self._verification_repo

    @property
    def review_repo(self) -> ReviewRepository:
        if self._review_repo is None:
            self._review_repo = ReviewRepository(get_pool())
        return self._review_repo

    async def list_pending_verifications(
        self,
        limit: int = 50,
        offset: int = 0,
    ) -> Tuple[list[Dict[str, Any]], Dict[str, Any]]:
        """List pending verifications."""
        verifications, total = await self.verification_repo.list_pending(
            limit=min(limit, 100),
            offset=offset,
        )

        pagination = {
            "total": total,
            "limit": limit,
            "offset": offset,
            "page": (offset // limit) + 1,
            "total_pages": (total + limit - 1) // limit,
            "has_next": (offset + limit) < total,
            "has_prev": offset > 0,
        }

        return verifications, pagination

    async def approve_verification(
        self,
        verification_id: str,
        admin_id: str,
    ) -> Dict[str, Any]:
        """Approve a verification."""
        verification = await self.verification_repo.get_by_id(verification_id)
        if not verification:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Verification not found")

        if verification["verification_status"] != "pending":
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                f"Cannot approve verification with status: {verification['verification_status']}",
            )

        # Approve verification
        approved = await self.verification_repo.approve(verification_id, admin_id)

        # Update review to mark as verified
        review = await self.review_repo.get_by_id(verification["review_id"])
        if review:
            # Update review in database to set is_verified = TRUE
            pool = get_pool()
            async with pool.acquire() as conn:
                async with conn.cursor() as cur:
                    await cur.execute(
                        "UPDATE reviews SET is_verified = TRUE WHERE id = %s",
                        (verification["review_id"],),
                    )

        logger.info(
            "verification_approved_admin",
            verification_id=verification_id,
            review_id=verification["review_id"],
            admin_id=admin_id,
        )

        return approved

    async def reject_verification(
        self,
        verification_id: str,
        admin_id: str,
        reason: str,
    ) -> Dict[str, Any]:
        """Reject a verification."""
        verification = await self.verification_repo.get_by_id(verification_id)
        if not verification:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Verification not found")

        if verification["verification_status"] != "pending":
            raise HTTPException(
                status.HTTP_400_BAD_REQUEST,
                f"Cannot reject verification with status: {verification['verification_status']}",
            )

        # Reject verification
        rejected = await self.verification_repo.reject(verification_id, admin_id, reason)

        logger.info(
            "verification_rejected_admin",
            verification_id=verification_id,
            review_id=verification["review_id"],
            admin_id=admin_id,
            reason=reason,
        )

        return rejected
