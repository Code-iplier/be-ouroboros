"""Data access layer for the reviews table."""

import uuid
from typing import Any, Optional

import aiomysql

from app.core.logging import get_logger

logger = get_logger(__name__)


class ReviewRepository:
    """CRUD operations on the ``reviews`` table."""

    def __init__(self, pool: aiomysql.Pool) -> None:
        self.pool = pool

    async def create(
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
    ) -> dict[str, Any]:
        """Create a new review."""
        review_id = str(uuid.uuid4())
        is_verified = user_id is not None and not is_anonymous

        query = """
            INSERT INTO reviews 
            (id, college_id, user_id, is_anonymous, is_verified, title, content, rating,
             academics_rating, infrastructure_rating, placement_rating, campus_life_rating,
             fees_rating, course_id, batch_year, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'approved')
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(
                    query,
                    (
                        review_id,
                        college_id,
                        user_id,
                        is_anonymous,
                        is_verified,
                        title,
                        content,
                        rating,
                        academics_rating,
                        infrastructure_rating,
                        placement_rating,
                        campus_life_rating,
                        fees_rating,
                        course_id,
                        batch_year,
                    ),
                )

        logger.info("review_created", review_id=review_id, college_id=college_id)
        return await self.get_by_id(review_id)  # type: ignore

    async def get_by_id(self, review_id: str) -> Optional[dict[str, Any]]:
        """Get review by ID."""
        query = """
            SELECT id, college_id, user_id, is_anonymous, is_verified, title, content, rating,
                   academics_rating, infrastructure_rating, placement_rating, campus_life_rating,
                   fees_rating, course_id, batch_year, helpful_count, status, is_deleted,
                   deleted_at, created_at, updated_at
            FROM reviews WHERE id = %s AND is_deleted = FALSE
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(query, (review_id,))
                row = await cur.fetchone()
                return dict(row) if row else None

    async def list_by_college(
        self,
        college_id: str,
        limit: int = 20,
        offset: int = 0,
        sort_by: str = "created_at",
    ) -> tuple[list[dict[str, Any]], int]:
        """List reviews for a college with pagination."""
        allowed_sorts = ["created_at", "rating", "helpful_count"]
        sort_column = sort_by if sort_by in allowed_sorts else "created_at"

        count_query = """
            SELECT COUNT(*) as total FROM reviews
            WHERE college_id = %s AND status = 'approved' AND is_deleted = FALSE
        """

        list_query = f"""
            SELECT id, college_id, user_id, is_anonymous, is_verified, title, content, rating,
                   academics_rating, infrastructure_rating, placement_rating, campus_life_rating,
                   fees_rating, course_id, batch_year, helpful_count, status, is_deleted,
                   deleted_at, created_at, updated_at
            FROM reviews
            WHERE college_id = %s AND status = 'approved' AND is_deleted = FALSE
            ORDER BY {sort_column} DESC
            LIMIT %s OFFSET %s
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(count_query, (college_id,))
                count_result = await cur.fetchone()
                total = count_result["total"] if count_result else 0

                await cur.execute(list_query, (college_id, limit, offset))
                rows = await cur.fetchall()
                reviews = [dict(row) for row in rows] if rows else []

        return reviews, total

    async def list_by_user(
        self,
        user_id: str,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        """List reviews by a user."""
        count_query = """
            SELECT COUNT(*) as total FROM reviews
            WHERE user_id = %s AND is_deleted = FALSE
        """

        list_query = """
            SELECT id, college_id, user_id, is_anonymous, is_verified, title, content, rating,
                   academics_rating, infrastructure_rating, placement_rating, campus_life_rating,
                   fees_rating, course_id, batch_year, helpful_count, status, is_deleted,
                   deleted_at, created_at, updated_at
            FROM reviews
            WHERE user_id = %s AND is_deleted = FALSE
            ORDER BY created_at DESC
            LIMIT %s OFFSET %s
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(count_query, (user_id,))
                count_result = await cur.fetchone()
                total = count_result["total"] if count_result else 0

                await cur.execute(list_query, (user_id, limit, offset))
                rows = await cur.fetchall()
                reviews = [dict(row) for row in rows] if rows else []

        return reviews, total

    async def soft_delete(self, review_id: str) -> None:
        """Soft delete review."""
        query = """
            UPDATE reviews 
            SET is_deleted = TRUE, deleted_at = CURRENT_TIMESTAMP, updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query, (review_id,))

        logger.info("review_deleted", review_id=review_id)

    async def increment_helpful(self, review_id: str) -> None:
        """Increment helpful count."""
        query = "UPDATE reviews SET helpful_count = helpful_count + 1 WHERE id = %s"

        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query, (review_id,))
