#!/usr/bin/env python3
"""Database migration runner."""

import asyncio
import os
import sys
from pathlib import Path

from app.core.database import PoolConfig, create_pool, get_pool
from app.core.logging import get_logger, setup_logging

logger = get_logger(__name__)

# Path to migrations folder
MIGRATIONS_DIR = Path(__file__).parent.parent / "migrations"


async def run_migrations():
    """Run all SQL migration files in order."""
    # Load configuration
    from app.config import settings

    setup_logging(log_level="INFO", environment="development")

    # Create database pool
    pool_config = PoolConfig(
        host=settings.get_db_host(),
        port=settings.get_db_port(),
        db=settings.get_db_name(),
        user=settings.get_db_user(),
        password=settings.get_db_password(),
        pool_size=1,
    )

    try:
        await create_pool(pool_config)
        logger.info("database_pool_created")

        # Get pool
        pool = get_pool()

        # Run migrations
        migration_files = sorted([f for f in MIGRATIONS_DIR.glob("*.sql") if f.is_file()])

        if not migration_files:
            logger.warning("no_migrations_found", migrations_dir=str(MIGRATIONS_DIR))
            return

        for migration_file in migration_files:
            logger.info("running_migration", file=migration_file.name)

            with open(migration_file, "r", encoding="utf-8") as f:
                sql_content = f.read()

            # Split by semicolon and execute each statement
            statements = [stmt.strip() for stmt in sql_content.split(";") if stmt.strip()]

            async with pool.acquire() as conn:
                async with conn.cursor() as cur:
                    for stmt in statements:
                        try:
                            await cur.execute(stmt)
                            logger.debug("executed_statement", statement=stmt[:100])
                        except Exception as e:
                            logger.error("migration_error", file=migration_file.name, error=str(e))
                            # Continue on some errors (e.g., table already exists)
                            if "already exists" not in str(e):
                                raise

            logger.info("migration_completed", file=migration_file.name)

        logger.info("all_migrations_completed")

    except Exception as e:
        logger.error("migration_failed", error=str(e))
        raise
    finally:
        from app.core.database import close_pool

        await close_pool()


if __name__ == "__main__":
    asyncio.run(run_migrations())
