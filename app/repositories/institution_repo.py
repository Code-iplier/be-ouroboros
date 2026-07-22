"""Data access layer for the institutions table."""

import uuid
from typing import Any, Optional

import aiomysql

from app.core.logging import get_logger

logger = get_logger(__name__)


class InstitutionRepository:
    """CRUD operations on the ``institutions`` table."""

    def __init__(self, pool: aiomysql.Pool) -> None:
        self.pool = pool

    async def create(
        self,
        name: str,
        state_id: str,
        district: str,
        city: str,
        established_year: int,
        college_type: str,
        acronym: Optional[str] = None,
        website: Optional[str] = None,
        affiliation: Optional[str] = None,
        university_name: Optional[str] = None,
        placement_rate: Optional[float] = None,
        average_package: Optional[float] = None,
        student_count: Optional[int] = None,
        faculty_count: Optional[int] = None,
    ) -> dict[str, Any]:
        """Create a new institution."""
        inst_id = str(uuid.uuid4())
        query = """
            INSERT INTO institutions 
            (id, name, acronym, state_id, district, city, established_year, website, 
             college_type, affiliation, university_name, placement_rate, average_package, 
             student_count, faculty_count, ranking_score, rank_position)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 0.0, 999999)
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(
                    query,
                    (
                        inst_id,
                        name,
                        acronym,
                        state_id,
                        district,
                        city,
                        established_year,
                        website,
                        college_type,
                        affiliation,
                        university_name,
                        placement_rate,
                        average_package,
                        student_count,
                        faculty_count,
                    ),
                )

        logger.info("institution_created", institution_id=inst_id, name=name)
        return await self.get_by_id(inst_id)  # type: ignore

    async def get_by_id(self, institution_id: str) -> Optional[dict[str, Any]]:
        """Get institution by ID."""
        query = """
            SELECT id, name, acronym, state_id, district, city, established_year,
                   website, ranking_score, rank_position, college_type,
                   affiliation, university_name, placement_rate, average_package,
                   student_count, faculty_count,
                   course_count, review_count, verified_review_count, avg_rating,
                   is_active, created_at, updated_at
            FROM institutions WHERE id = %s AND is_active = TRUE AND deleted_at IS NULL
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(query, (institution_id,))
                row = await cur.fetchone()
                return dict(row) if row else None

    async def list_by_state(
        self,
        state_id: str,
        limit: int = 50,
        offset: int = 0,
        sort_by: str = "rank_position",
    ) -> tuple[list[dict[str, Any]], int]:
        """List institutions by state with pagination."""
        # Validate sort column
        allowed_sorts = ["rank_position", "avg_rating", "placement_rate", "established_year"]
        sort_column = sort_by if sort_by in allowed_sorts else "rank_position"

        count_query = """
            SELECT COUNT(*) as total FROM institutions
            WHERE state_id = %s AND is_active = TRUE AND deleted_at IS NULL
        """

        list_query = f"""
            SELECT id, name, acronym, state_id, district, city, established_year,
                   website, ranking_score, rank_position, college_type,
                   affiliation, university_name, placement_rate, average_package,
                   student_count, faculty_count,
                   course_count, review_count, verified_review_count, avg_rating,
                   is_active, created_at, updated_at
            FROM institutions
            WHERE state_id = %s AND is_active = TRUE AND deleted_at IS NULL
            ORDER BY {sort_column} ASC
            LIMIT %s OFFSET %s
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(count_query, (state_id,))
                count_result = await cur.fetchone()
                total = count_result["total"] if count_result else 0

                await cur.execute(list_query, (state_id, limit, offset))
                rows = await cur.fetchall()
                institutions = [dict(row) for row in rows] if rows else []

        return institutions, total

    async def search(
        self,
        query_text: str,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        """Full-text search institutions by name/acronym."""
        count_query = """
            SELECT COUNT(*) as total FROM institutions
            WHERE (name LIKE %s OR acronym LIKE %s) 
              AND is_active = TRUE AND deleted_at IS NULL
        """

        search_query = """
            SELECT id, name, acronym, state_id, district, city, established_year,
                   website, ranking_score, rank_position, college_type,
                   affiliation, university_name, placement_rate, average_package,
                   student_count, faculty_count,
                   course_count, review_count, verified_review_count, avg_rating,
                   is_active, created_at, updated_at
            FROM institutions
            WHERE (name LIKE %s OR acronym LIKE %s) 
              AND is_active = TRUE AND deleted_at IS NULL
            ORDER BY rank_position ASC
            LIMIT %s OFFSET %s
        """

        search_term = f"%{query_text}%"

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(count_query, (search_term, search_term))
                count_result = await cur.fetchone()
                total = count_result["total"] if count_result else 0

                await cur.execute(search_query, (search_term, search_term, limit, offset))
                rows = await cur.fetchall()
                institutions = [dict(row) for row in rows] if rows else []

        return institutions, total

    async def update(
        self,
        institution_id: str,
        name: Optional[str] = None,
        acronym: Optional[str] = None,
        university_name: Optional[str] = None,
        placement_rate: Optional[float] = None,
        average_package: Optional[float] = None,
        student_count: Optional[int] = None,
        faculty_count: Optional[int] = None,
    ) -> dict[str, Any]:
        """Update institution."""
        updates = []
        params = []

        if name is not None:
            updates.append("name = %s")
            params.append(name)
        if acronym is not None:
            updates.append("acronym = %s")
            params.append(acronym)
        if university_name is not None:
            updates.append("university_name = %s")
            params.append(university_name)
        if placement_rate is not None:
            updates.append("placement_rate = %s")
            params.append(placement_rate)
        if average_package is not None:
            updates.append("average_package = %s")
            params.append(average_package)
        if student_count is not None:
            updates.append("student_count = %s")
            params.append(student_count)
        if faculty_count is not None:
            updates.append("faculty_count = %s")
            params.append(faculty_count)

        if not updates:
            return await self.get_by_id(institution_id)  # type: ignore

        updates.append("updated_at = CURRENT_TIMESTAMP")
        query = f"UPDATE institutions SET {', '.join(updates)} WHERE id = %s"
        params.append(institution_id)

        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query, params)

        logger.info("institution_updated", institution_id=institution_id)
        return await self.get_by_id(institution_id)  # type: ignore

    async def soft_delete(self, institution_id: str) -> None:
        """Soft delete institution."""
        query = "UPDATE institutions SET deleted_at = CURRENT_TIMESTAMP, is_active = FALSE WHERE id = %s"

        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query, (institution_id,))

        logger.info("institution_deleted", institution_id=institution_id)

    async def increment_review_count(self, institution_id: str, is_verified: bool = False) -> None:
        """Increment review counters."""
        if is_verified:
            query = """
                UPDATE institutions 
                SET review_count = review_count + 1,
                    verified_review_count = verified_review_count + 1
                WHERE id = %s
            """
        else:
            query = """
                UPDATE institutions 
                SET review_count = review_count + 1
                WHERE id = %s
            """

        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query, (institution_id,))

    async def update_avg_rating(self, institution_id: str) -> None:
        """Update average rating from reviews."""
        query = """
            UPDATE institutions i
            SET avg_rating = COALESCE(
                (SELECT AVG(rating) FROM reviews 
                 WHERE college_id = i.id AND status = 'approved' AND is_deleted = FALSE),
                0.0
            )
            WHERE i.id = %s
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query, (institution_id,))
