"""Data access layer for the users table."""

import re
import uuid
from datetime import datetime
from typing import Any, Optional

import aiomysql
import pymysql.err

from app.core.logging import get_logger
from app.security.password_util import hash_password
from app.utils.exceptions import DuplicateError

logger = get_logger(__name__)

# MySQL error codes
_MYSQL_ER_DUP_ENTRY = 1062

# Regex to extract key name from MySQL duplicate entry error message
_DUP_KEY_PATTERN = re.compile(r"for key '(?:\w+\.)?(\w+)'")


def _extract_duplicate_key_field(exc: pymysql.err.IntegrityError) -> Optional[str]:
    """Extract the violated unique key field name from a MySQL IntegrityError."""
    if len(exc.args) < 2:
        return None
    error_msg = str(exc.args[1]) if exc.args[1] else ""
    match = _DUP_KEY_PATTERN.search(error_msg)
    return match.group(1) if match else None


class UserRepository:
    """CRUD operations on the ``users`` table."""

    def __init__(self, pool: aiomysql.Pool) -> None:
        self.pool = pool

    async def create(
        self,
        email: str,
        password_hash: str,
        full_name: str,
    ) -> dict[str, Any]:
        """Create a new user."""
        user_id = str(uuid.uuid4())
        query = """
            INSERT INTO users (id, email, password_hash, full_name, is_active, email_verified)
            VALUES (%s, %s, %s, %s, TRUE, FALSE)
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                try:
                    await cur.execute(query, (user_id, email, password_hash, full_name))
                except pymysql.err.IntegrityError as e:
                    field = _extract_duplicate_key_field(e)
                    if field == "email":
                        raise DuplicateError(f"Email '{email}' is already in use")
                    raise

        logger.info("user_created", user_id=user_id, email=email)
        return await self.get_by_id(user_id)  # type: ignore

    async def get_by_id(self, user_id: str) -> Optional[dict[str, Any]]:
        """Get user by ID."""
        query = """
            SELECT id, email, password_hash, full_name, college_id, graduation_year,
                   degree_type, is_active, email_verified, created_at, updated_at
            FROM users WHERE id = %s AND is_active = TRUE
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(query, (user_id,))
                row = await cur.fetchone()
                return dict(row) if row else None

    async def get_by_email(self, email: str) -> Optional[dict[str, Any]]:
        """Get user by email."""
        query = """
            SELECT id, email, password_hash, full_name, college_id, graduation_year,
                   degree_type, is_active, email_verified, created_at, updated_at
            FROM users WHERE email = %s AND is_active = TRUE
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(query, (email,))
                row = await cur.fetchone()
                return dict(row) if row else None

    async def update_profile(
        self,
        user_id: str,
        college_id: Optional[str] = None,
        graduation_year: Optional[int] = None,
        degree_type: Optional[str] = None,
    ) -> dict[str, Any]:
        """Update user profile."""
        query = """
            UPDATE users
            SET college_id = COALESCE(%s, college_id),
                graduation_year = COALESCE(%s, graduation_year),
                degree_type = COALESCE(%s, degree_type),
                updated_at = CURRENT_TIMESTAMP
            WHERE id = %s
        """

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(query, (college_id, graduation_year, degree_type, user_id))

        logger.info("user_profile_updated", user_id=user_id)
        return await self.get_by_id(user_id)  # type: ignore

    async def email_exists(self, email: str) -> bool:
        """Check if email already exists."""
        query = "SELECT COUNT(*) as count FROM users WHERE email = %s"

        async with self.pool.acquire() as conn:
            async with conn.cursor(aiomysql.DictCursor) as cur:
                await cur.execute(query, (email,))
                row = await cur.fetchone()
                return row["count"] > 0 if row else False

    async def deactivate(self, user_id: str) -> None:
        """Soft delete user."""
        query = "UPDATE users SET is_active = FALSE, updated_at = CURRENT_TIMESTAMP WHERE id = %s"

        async with self.pool.acquire() as conn:
            async with conn.cursor() as cur:
                await cur.execute(query, (user_id,))

        logger.info("user_deactivated", user_id=user_id)
