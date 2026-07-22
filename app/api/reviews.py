"""Review API endpoints."""

from typing import Optional

from fastapi import APIRouter, Depends, Query, status

from app.middleware.auth_middleware import get_current_user, get_current_user_id, get_optional_user
from app.models.common import ErrorResponse, MessageResponse
from app.models.review import ReviewListResponse, ReviewResponse, SubmitReviewRequest
from app.services.review_service import ReviewService

router = APIRouter(prefix="/reviews", tags=["Reviews"])


@router.get(
    "/{college_id}",
    response_model=ReviewListResponse,
    summary="List reviews for a college",
    description="Returns paginated reviews for a specific college. "
    "Only approved reviews are returned. Sort by `created_at`, `rating`, or `helpful_count`.",
    responses={
        404: {"model": ErrorResponse, "description": "Institution not found"},
    },
)
async def list_college_reviews(
    college_id: str,
    limit: int = Query(20, ge=1, le=100, description="Results per page"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    sort_by: str = Query("created_at", description="Sort by: created_at, rating, helpful_count"),
    review_service: ReviewService = Depends(lambda: ReviewService()),
):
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


@router.get(
    "/user/{user_id}",
    response_model=ReviewListResponse,
    summary="List reviews by a user",
    description="Returns all reviews submitted by a specific user across all colleges.",
    responses={
        404: {"model": ErrorResponse, "description": "User not found"},
    },
)
async def list_user_reviews(
    user_id: str,
    limit: int = Query(20, ge=1, le=100, description="Results per page"),
    offset: int = Query(0, ge=0, description="Pagination offset"),
    review_service: ReviewService = Depends(lambda: ReviewService()),
):
    reviews, pagination = await review_service.list_user_reviews(
        user_id=user_id,
        limit=limit,
        offset=offset,
    )

    return ReviewListResponse(
        data=[ReviewResponse(**review) for review in reviews],
        **pagination,
    )


@router.post(
    "/{college_id}",
    response_model=ReviewResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submit a review",
    description="Submit a review for a college. "
    "Authentication is optional — if provided, the review is linked to your account; "
    "if omitted, the review is anonymous. "
    "Includes an overall rating (1-5) plus optional category ratings.",
    responses={
        404: {"model": ErrorResponse, "description": "Institution not found"},
    },
)
async def submit_review(
    college_id: str,
    request: SubmitReviewRequest,
    user: Optional[dict] = Depends(get_optional_user),
    review_service: ReviewService = Depends(lambda: ReviewService()),
):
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


@router.delete(
    "/{review_id}",
    response_model=MessageResponse,
    summary="Delete a review",
    description="Soft-delete your own review. Only the review author can delete it.",
    responses={
        401: {"model": ErrorResponse, "description": "Not authenticated"},
        403: {"model": ErrorResponse, "description": "Cannot delete this review (not the author)"},
        404: {"model": ErrorResponse, "description": "Review not found"},
    },
)
async def delete_review(
    review_id: str,
    user_id: str = Depends(get_current_user_id),
    review_service: ReviewService = Depends(lambda: ReviewService()),
):
    await review_service.delete_review(review_id, user_id)
    return {"message": "Review deleted successfully"}
