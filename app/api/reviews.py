"""Review API endpoints."""

from typing import Optional

from fastapi import APIRouter, Depends, Query, status

from app.middleware.auth_middleware import get_current_user, get_current_user_id, get_optional_user
from app.models.common import MessageResponse
from app.models.review import ReviewListResponse, ReviewResponse, SubmitReviewRequest
from app.services.review_service import ReviewService

router = APIRouter(prefix="/reviews", tags=["Reviews"])


@router.get("/{college_id}", response_model=ReviewListResponse)
async def list_college_reviews(
    college_id: str,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    sort_by: str = Query("created_at"),
    review_service: ReviewService = Depends(lambda: ReviewService()),
):
    """List reviews for a college."""
    reviews, pagination = await review_service.list_college_reviews(
        college_id=college_id,
        limit=limit,
        offset=offset,
        sort_by=sort_by,
    )

    return ReviewListResponse(
        data=[ReviewResponse(**review) for review in reviews],
        **pagination,
    )


@router.get("/user/{user_id}", response_model=ReviewListResponse)
async def list_user_reviews(
    user_id: str,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    review_service: ReviewService = Depends(lambda: ReviewService()),
):
    """List reviews by a user."""
    reviews, pagination = await review_service.list_user_reviews(
        user_id=user_id,
        limit=limit,
        offset=offset,
    )

    return ReviewListResponse(
        data=[ReviewResponse(**review) for review in reviews],
        **pagination,
    )


@router.post("/{college_id}", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
async def submit_review(
    college_id: str,
    request: SubmitReviewRequest,
    user: Optional[dict] = Depends(get_optional_user),
    review_service: ReviewService = Depends(lambda: ReviewService()),
):
    """Submit a review for a college."""
    user_id = user.get("sub") if user else None

    review = await review_service.submit_review(
        college_id=college_id,
        title=request.title,
        content=request.content,
        rating=request.rating,
        is_anonymous=request.is_anonymous,
        user_id=user_id,
        course_id=request.course_id,
        batch_year=request.batch_year,
        academics_rating=request.academics_rating,
        infrastructure_rating=request.infrastructure_rating,
        placement_rating=request.placement_rating,
        campus_life_rating=request.campus_life_rating,
        fees_rating=request.fees_rating,
    )

    return ReviewResponse(**review)


@router.delete("/{review_id}", response_model=MessageResponse)
async def delete_review(
    review_id: str,
    user_id: str = Depends(get_current_user_id),
    review_service: ReviewService = Depends(lambda: ReviewService()),
):
    """Delete a review."""
    await review_service.delete_review(review_id, user_id)
    return {"message": "Review deleted successfully"}
