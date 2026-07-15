"""Review management service."""

from typing import Any, Dict, Optional, Tuple

from fastapi import HTTPException, status

from app.core.database import get_pool
from app.core.logging import get_logger
from app.repositories.institution_repo import InstitutionRepository
from app.repositories.review_repo import ReviewRepository
from app.repositories.user_repo import UserRepository

logger = get_logger(__name__)


class ReviewService:
    """Review business logic."""

    def __init__(
        self,
        review_repo: Optional[ReviewRepository] = None,
        institution_repo: Optional[InstitutionRepository] = None,
        user_repo: Optional[UserRepository] = None,
    ) -> None:
        self._review_repo = review_repo
        self._institution_repo = institution_repo
        self._user_repo = user_repo

    @property
    def review_repo(self) -> ReviewRepository:
        if self._review_repo is None:
            self._review_repo = ReviewRepository(get_pool())
        return self._review_repo

    @property
    def institution_repo(self) -> InstitutionRepository:
        if self._institution_repo is None:
            self._institution_repo = InstitutionRepository(get_pool())
        return self._institution_repo

    @property
    def user_repo(self) -> UserRepository:
        if self._user_repo is None:
            self._user_repo = UserRepository(get_pool())
        return self._user_repo

    async def submit_review(
        self,
        college_id: str,
        title: str,
        content: str,
        rating: float,
        is_anonymous: bool = False,
        user_id: Optional[str] = None,
        course_id: Optional[str] = None,
        batch_year: Optional[int] = None,
        academics_rating: Optional[float] = None,
        infrastructure_rating: Optional[float] = None,
        placement_rating: Optional[float] = None,
        campus_life_rating: Optional[float] = None,
        fees_rating: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Submit a new review."""
        # Verify institution exists
        institution = await self.institution_repo.get_by_id(college_id)
        if not institution:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Institution not found")

        # Create review
        review = await self.review_repo.create(
            college_id=college_id,
            title=title,
            content=content,
            rating=rating,
            is_anonymous=is_anonymous,
            user_id=user_id,
            course_id=course_id,
            batch_year=batch_year,
            academics_rating=academics_rating,
            infrastructure_rating=infrastructure_rating,
            placement_rating=placement_rating,
            campus_life_rating=campus_life_rating,
            fees_rating=fees_rating,
        )

        # Increment review count on institution
        is_verified = user_id is not None and not is_anonymous
        await self.institution_repo.increment_review_count(college_id, is_verified)
        await self.institution_repo.update_avg_rating(college_id)

        logger.info("review_submitted", review_id=review["id"], college_id=college_id)
        return review

    async def get_review(self, review_id: str) -> Dict[str, Any]:
        """Get review details."""
        review = await self.review_repo.get_by_id(review_id)
        if not review:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Review not found")
        return review

    async def list_college_reviews(
        self,
        college_id: str,
        limit: int = 20,
        offset: int = 0,
        sort_by: str = "created_at",
    ) -> Tuple[list[Dict[str, Any]], Dict[str, Any]]:
        """List reviews for a college."""
        institution = await self.institution_repo.get_by_id(college_id)
        if not institution:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Institution not found")

        reviews, total = await self.review_repo.list_by_college(
            college_id=college_id,
            limit=min(limit, 100),
            offset=offset,
            sort_by=sort_by,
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

        return reviews, pagination

    async def list_user_reviews(
        self,
        user_id: str,
        limit: int = 20,
        offset: int = 0,
    ) -> Tuple[list[Dict[str, Any]], Dict[str, Any]]:
        """List reviews by a user."""
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")

        reviews, total = await self.review_repo.list_by_user(
            user_id=user_id,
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

        return reviews, pagination

    async def delete_review(self, review_id: str, user_id: str) -> None:
        """Delete a review (soft delete)."""
        review = await self.review_repo.get_by_id(review_id)
        if not review:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Review not found")

        # Only allow user to delete their own review
        if review["user_id"] != user_id and not user_id == "admin":
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Cannot delete this review")

        await self.review_repo.soft_delete(review_id)
        logger.info("review_deleted", review_id=review_id, user_id=user_id)
