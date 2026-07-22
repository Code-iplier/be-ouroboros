"""Data access layer for the cutoff_rounds table."""

import uuid
from typing import Any, Optional

import aiomysql

from app.core.logging import get_logger

logger = get_logger(__name__)


class CutoffRepository:
    """CRUD operations on the ``cutoff_rounds`` table."""

    def __init__(self, pool: aiomysql.Pool) -> None:
        self.pool = pool

    async def create(
        self,
        college_course_id: str,
        year: int,
        round_number: int,
        round_name: str,
        rank_open: Optional[int] = None,
        rank_close: Optional[int] = None,
        rank_open_general: Optional[int] = None,
        rank_close_general: Optional[int] = None,
        rank_open_obc: Optional[int] = None,
        rank_close_obc: Optional[int] = None,
        rank_open_sc: Optional[int] = None,
        rank_close_sc: Optional[int] = None,
        rank_open_st: Optional[int] = None,
        rank_close_st: Optional[int] = None,
        rank_open_ews: Optional[int] = None,
        rank_close_ews: Optional[int] = None,
        source: Optional[str] = None,
    ) -> dict[str, Any]:
        """Create a new cutoff round entry."""
        cutoff_id = str(uuid.uuid4())
        query = """
            INSERT INTO cutoff_rounds
            (id, college_course_id, year, round_number, round_name,
             rank_open, rank_close,
             rank_open_general, rank_close_general,
             rank_open_obc, rank_close_obc,
             rank_open_sc, rank_close_sc,
             rank_open_st, rank_close_st,
             rank_open_ews, rank_close_ews,
             source)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(
                    query,
                    (
                        cutoff_id,
                        college_course_id,
                        year,
                        round_number,
                        round_name,
                        rank_open,
                        rank_close,
                        rank_open_general,
                        rank_close_general,
                        rank_open_obc,
                        rank_close_obc,
                        rank_open_sc,
                        rank_close_sc,
                        rank_open_st,
                        rank_close_st,
                        rank_open_ews,
                        rank_close_ews,
                        source,
                    ),
                )

        logger.info("cutoff_round_created", cutoff_id=cutoff_id, college_course_id=college_course_id)
        return await self.get_by_id(cutoff_id)  # type: ignore

    async def get_by_id(self, cutoff_id: str) -> Optional[dict[str, Any]]:
        """Get a cutoff round by ID."""
        query = """
            SELECT id, college_course_id, year, round_number, round_name,
                   rank_open, rank_close,
                   rank_open_general, rank_close_general,
                   rank_open_obc, rank_close_obc,
                   rank_open_sc, rank_close_sc,
                   rank_open_st, rank_close_st,
                   rank_open_ews, rank_close_ews,
                   source, last_verified_at, is_active, created_at, updated_at
            FROM cutoff_rounds WHERE id = %s AND is_active = TRUE
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(query, (cutoff_id,))
                row = await cur.fetchone()
                return dict(row) if row else None

    async def list_by_college_course(
        self,
        college_course_id: str,
        year: Optional[int] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        """List cutoff rounds for a college_course, optionally filtered by year."""
        if year is not None:
            count_query = """
                SELECT COUNT(*) as total FROM cutoff_rounds
                WHERE college_course_id = %s AND year = %s AND is_active = TRUE
            """
            list_query = """
                SELECT id, college_course_id, year, round_number, round_name,
                       rank_open, rank_close,
                       rank_open_general, rank_close_general,
                       rank_open_obc, rank_close_obc,
                       rank_open_sc, rank_close_sc,
                       rank_open_st, rank_close_st,
                       rank_open_ews, rank_close_ews,
                       source, last_verified_at, is_active, created_at, updated_at
                FROM cutoff_rounds
                WHERE college_course_id = %s AND year = %s AND is_active = TRUE
                ORDER BY round_number ASC
                LIMIT %s OFFSET %s
            """
            params_count = (college_course_id, year)
            params_list = (college_course_id, year, limit, offset)
        else:
            count_query = """
                SELECT COUNT(*) as total FROM cutoff_rounds
                WHERE college_course_id = %s AND is_active = TRUE
            """
            list_query = """
                SELECT id, college_course_id, year, round_number, round_name,
                       rank_open, rank_close,
                       rank_open_general, rank_close_general,
                       rank_open_obc, rank_close_obc,
                       rank_open_sc, rank_close_sc,
                       rank_open_st, rank_close_st,
                       rank_open_ews, rank_close_ews,
                       source, last_verified_at, is_active, created_at, updated_at
                FROM cutoff_rounds
                WHERE college_course_id = %s AND is_active = TRUE
                ORDER BY year DESC, round_number ASC
                LIMIT %s OFFSET %s
            """
            params_count = (college_course_id,)
            params_list = (college_course_id, limit, offset)

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(count_query, params_count)
                count_result = await cur.fetchone()
                total = count_result["total"] if count_result else 0

                await cur.execute(list_query, params_list)
                rows = await cur.fetchall()
                rounds = [dict(row) for row in rows] if rows else []

        return rounds, total

    async def list_by_college(
        self,
        college_id: str,
        year: Optional[int] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        """List all cutoff rounds for a college (across all courses)."""
        if year is not None:
            count_query = """
                SELECT COUNT(*) as total FROM cutoff_rounds cr
                JOIN college_courses cc ON cr.college_course_id = cc.id
                WHERE cc.college_id = %s AND cr.year = %s AND cr.is_active = TRUE
            """
            list_query = """
                SELECT cr.id, cr.college_course_id, cr.year, cr.round_number, cr.round_name,
                       cr.rank_open, cr.rank_close,
                       cr.rank_open_general, cr.rank_close_general,
                       cr.rank_open_obc, cr.rank_close_obc,
                       cr.rank_open_sc, cr.rank_close_sc,
                       cr.rank_open_st, cr.rank_close_st,
                       cr.rank_open_ews, cr.rank_close_ews,
                       cr.source, cr.last_verified_at, cr.is_active, cr.created_at, cr.updated_at
                FROM cutoff_rounds cr
                JOIN college_courses cc ON cr.college_course_id = cc.id
                WHERE cc.college_id = %s AND cr.year = %s AND cr.is_active = TRUE
                ORDER BY cc.course_id, cr.round_number ASC
                LIMIT %s OFFSET %s
            """
            params_count = (college_id, year)
            params_list = (college_id, year, limit, offset)
        else:
            count_query = """
                SELECT COUNT(*) as total FROM cutoff_rounds cr
                JOIN college_courses cc ON cr.college_course_id = cc.id
                WHERE cc.college_id = %s AND cr.is_active = TRUE
            """
            list_query = """
                SELECT cr.id, cr.college_course_id, cr.year, cr.round_number, cr.round_name,
                       cr.rank_open, cr.rank_close,
                       cr.rank_open_general, cr.rank_close_general,
                       cr.rank_open_obc, cr.rank_close_obc,
                       cr.rank_open_sc, cr.rank_close_sc,
                       cr.rank_open_st, cr.rank_close_st,
                       cr.rank_open_ews, cr.rank_close_ews,
                       cr.source, cr.last_verified_at, cr.is_active, cr.created_at, cr.updated_at
                FROM cutoff_rounds cr
                JOIN college_courses cc ON cr.college_course_id = cc.id
                WHERE cc.college_id = %s AND cr.is_active = TRUE
                ORDER BY cr.year DESC, cc.course_id, cr.round_number ASC
                LIMIT %s OFFSET %s
            """
            params_count = (college_id,)
            params_list = (college_id, limit, offset)

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(count_query, params_count)
                count_result = await cur.fetchone()
                total = count_result["total"] if count_result else 0

                await cur.execute(list_query, params_list)
                rows = await cur.fetchall()
                rounds = [dict(row) for row in rows] if rows else []

        return rounds, total

    async def update(
        self,
        cutoff_id: str,
        rank_open: Optional[int] = None,
        rank_close: Optional[int] = None,
        rank_open_general: Optional[int] = None,
        rank_close_general: Optional[int] = None,
        rank_open_obc: Optional[int] = None,
        rank_close_obc: Optional[int] = None,
        rank_open_sc: Optional[int] = None,
        rank_close_sc: Optional[int] = None,
        rank_open_st: Optional[int] = None,
        rank_close_st: Optional[int] = None,
        rank_open_ews: Optional[int] = None,
        rank_close_ews: Optional[int] = None,
        source: Optional[str] = None,
    ) -> dict[str, Any]:
        """Update a cutoff round entry."""
        updates = []
        params: list[Any] = []

        field_map = {
            "rank_open": rank_open,
            "rank_close": rank_close,
            "rank_open_general": rank_open_general,
            "rank_close_general": rank_close_general,
            "rank_open_obc": rank_open_obc,
            "rank_close_obc": rank_close_obc,
            "rank_open_sc": rank_open_sc,
            "rank_close_sc": rank_close_sc,
            "rank_open_st": rank_open_st,
            "rank_close_st": rank_close_st,
            "rank_open_ews": rank_open_ews,
            "rank_close_ews": rank_close_ews,
            "source": source,
        }

        for col, val in field_map.items():
            if val is not None:
                updates.append(f"{col} = %s")
                params.append(val)

        if not updates:
            return await self.get_by_id(cutoff_id)  # type: ignore

        updates.append("updated_at = CURRENT_TIMESTAMP")
        query = f"UPDATE cutoff_rounds SET {', '.join(updates)} WHERE id = %s"
        params.append(cutoff_id)

        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query, params)

        logger.info("cutoff_round_updated", cutoff_id=cutoff_id)
        return await self.get_by_id(cutoff_id)  # type: ignore

    async def soft_delete(self, cutoff_id: str) -> None:
        """Soft delete a cutoff round."""
        query = "UPDATE cutoff_rounds SET is_active = FALSE, updated_at = CURRENT_TIMESTAMP WHERE id = %s"

        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query, (cutoff_id,))

        logger.info("cutoff_round_deleted", cutoff_id=cutoff_id)
