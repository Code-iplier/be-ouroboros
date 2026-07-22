"""Data access layer for the institution_rankings table."""

import uuid
from typing import Any, Optional

import aiomysql

from app.core.logging import get_logger

logger = get_logger(__name__)


class RankingRepository:
    """CRUD operations on the ``institution_rankings`` table."""

    def __init__(self, pool: aiomysql.Pool) -> None:
        self.pool = pool

    async def create(
        self,
        institution_id: str,
        year: int,
        nirf_ranking: Optional[int] = None,
        qs_world_ranking: Optional[int] = None,
        toi_ranking: Optional[int] = None,
    ) -> dict[str, Any]:
        """Create a new ranking entry."""
        ranking_id = str(uuid.uuid4())
        query = """
            INSERT INTO institution_rankings
            (id, institution_id, year, nirf_ranking, qs_world_ranking, toi_ranking)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(
                    query,
                    (ranking_id, institution_id, year, nirf_ranking, qs_world_ranking, toi_ranking),
                )

        logger.info("ranking_created", ranking_id=ranking_id, institution_id=institution_id)
        return await self.get_by_id(ranking_id)  # type: ignore

    async def get_by_id(self, ranking_id: str) -> Optional[dict[str, Any]]:
        """Get a ranking entry by ID."""
        query = """
            SELECT id, institution_id, year, nirf_ranking, qs_world_ranking, toi_ranking,
                   is_active, created_at, updated_at
            FROM institution_rankings WHERE id = %s AND is_active = TRUE
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(query, (ranking_id,))
                row = await cur.fetchone()
                return dict(row) if row else None

    async def list_by_institution(
        self,
        institution_id: str,
        year: Optional[int] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        """List ranking entries for an institution, optionally filtered by year."""
        if year is not None:
            count_query = """
                SELECT COUNT(*) as total FROM institution_rankings
                WHERE institution_id = %s AND year = %s AND is_active = TRUE
            """
            list_query = """
                SELECT id, institution_id, year, nirf_ranking, qs_world_ranking, toi_ranking,
                       is_active, created_at, updated_at
                FROM institution_rankings
                WHERE institution_id = %s AND year = %s AND is_active = TRUE
                ORDER BY year DESC
                LIMIT %s OFFSET %s
            """
            params_count = (institution_id, year)
            params_list = (institution_id, year, limit, offset)
        else:
            count_query = """
                SELECT COUNT(*) as total FROM institution_rankings
                WHERE institution_id = %s AND is_active = TRUE
            """
            list_query = """
                SELECT id, institution_id, year, nirf_ranking, qs_world_ranking, toi_ranking,
                       is_active, created_at, updated_at
                FROM institution_rankings
                WHERE institution_id = %s AND is_active = TRUE
                ORDER BY year DESC
                LIMIT %s OFFSET %s
            """
            params_count = (institution_id,)
            params_list = (institution_id, limit, offset)

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(count_query, params_count)
                count_result = await cur.fetchone()
                total = count_result["total"] if count_result else 0

                await cur.execute(list_query, params_list)
                rows = await cur.fetchall()
                rankings = [dict(row) for row in rows] if rows else []

        return rankings, total

    async def update(
        self,
        ranking_id: str,
        nirf_ranking: Optional[int] = None,
        qs_world_ranking: Optional[int] = None,
        toi_ranking: Optional[int] = None,
    ) -> dict[str, Any]:
        """Update a ranking entry."""
        updates = []
        params: list[Any] = []

        field_map = {
            "nirf_ranking": nirf_ranking,
            "qs_world_ranking": qs_world_ranking,
            "toi_ranking": toi_ranking,
        }

        for col, val in field_map.items():
            if val is not None:
                updates.append(f"{col} = %s")
                params.append(val)

        if not updates:
            return await self.get_by_id(ranking_id)  # type: ignore

        updates.append("updated_at = CURRENT_TIMESTAMP")
        query = f"UPDATE institution_rankings SET {', '.join(updates)} WHERE id = %s"
        params.append(ranking_id)

        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query, params)

        logger.info("ranking_updated", ranking_id=ranking_id)
        return await self.get_by_id(ranking_id)  # type: ignore

    async def soft_delete(self, ranking_id: str) -> None:
        """Soft delete a ranking entry."""
        query = "UPDATE institution_rankings SET is_active = FALSE, updated_at = CURRENT_TIMESTAMP WHERE id = %s"

        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query, (ranking_id,))

        logger.info("ranking_deleted", ranking_id=ranking_id)
