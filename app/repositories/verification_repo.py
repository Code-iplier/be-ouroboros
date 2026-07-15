"""Data access layer for the review_verifications table."""

import uuid
from typing import Any, Optional

import aiomysql

from app.core.logging import get_logger

logger = get_logger(__name__)


class VerificationRepository:
    """CRUD operations on the ``review_verifications`` table."""

    def __init__(self, pool: aiomysql.Pool) -> None:
        self.pool = pool

    async def create(
        self,
        review_id: str,
        user_id: str,
        document_type: str,
        document_url: str,
    ) -> dict[str, Any]:
        """Create a verification record."""
        verification_id = str(uuid.uuid4())

        query = """
            INSERT INTO review_verifications 
            (id, review_id, user_id, document_type, document_url, verification_status)
            VALUES (%s, %s, %s, %s, %s, 'pending')
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(
                    query,
                    (verification_id, review_id, user_id, document_type, document_url),
                )

        logger.info("verification_created", verification_id=verification_id, review_id=review_id)
        return await self.get_by_id(verification_id)  # type: ignore

    async def get_by_id(self, verification_id: str) -> Optional[dict[str, Any]]:
        """Get verification by ID."""
        query = """
            SELECT id, review_id, user_id, document_type, document_url, verification_status,
                   verified_by_admin, verification_date, rejection_reason, created_at, updated_at
            FROM review_verifications WHERE id = %s
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(query, (verification_id,))
                row = await cur.fetchone()
                return dict(row) if row else None

    async def get_by_review_id(self, review_id: str) -> Optional[dict[str, Any]]:
        """Get verification by review ID."""
        query = """
            SELECT id, review_id, user_id, document_type, document_url, verification_status,
                   verified_by_admin, verification_date, rejection_reason, created_at, updated_at
            FROM review_verifications WHERE review_id = %s
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(query, (review_id,))
                row = await cur.fetchone()
                return dict(row) if row else None

    async def list_pending(
        self,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        """List pending verifications."""
        count_query = """
            SELECT COUNT(*) as total FROM review_verifications
            WHERE verification_status = 'pending'
        """

        list_query = """
            SELECT id, review_id, user_id, document_type, document_url, verification_status,
                   verified_by_admin, verification_date, rejection_reason, created_at, updated_at
            FROM review_verifications
            WHERE verification_status = 'pending'
            ORDER BY created_at ASC
            LIMIT %s OFFSET %s
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(count_query)
                count_result = await cur.fetchone()
                total = count_result["total"] if count_result else 0

                await cur.execute(list_query, (limit, offset))
                rows = await cur.fetchall()
                verifications = [dict(row) for row in rows] if rows else []

        return verifications, total

    async def approve(
        self,
        verification_id: str,
        admin_id: str,
    ) -> dict[str, Any]:
        """Approve a verification."""
        query = """
            UPDATE review_verifications
            SET verification_status = 'approved',
                verified_by_admin = %s,
                verification_date = CURRENT_TIMESTAMP,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query, (admin_id, verification_id))

        logger.info("verification_approved", verification_id=verification_id, admin_id=admin_id)
        return await self.get_by_id(verification_id)  # type: ignore

    async def reject(
        self,
        verification_id: str,
        admin_id: str,
        reason: str,
    ) -> dict[str, Any]:
        """Reject a verification."""
        query = """
            UPDATE review_verifications
            SET verification_status = 'rejected',
                verified_by_admin = %s,
                verification_date = CURRENT_TIMESTAMP,
                rejection_reason = %s,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query, (admin_id, reason, verification_id))

        logger.info(
            "verification_rejected",
            verification_id=verification_id,
            admin_id=admin_id,
            reason=reason,
        )
        return await self.get_by_id(verification_id)  # type: ignore
