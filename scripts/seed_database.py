#!/usr/bin/env python3
"""Seed database with initial data."""

import asyncio

from app.core.database import PoolConfig, close_pool, create_pool, get_pool
from app.core.logging import get_logger, setup_logging

logger = get_logger(__name__)


async def seed_database():
    """Seed database with initial institutions data."""
    from app.config import settings

    setup_logging(log_level="INFO", environment="development")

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
        pool = get_pool()

        logger.info("seeding_database")

        # Sample institutions data
        institutions = [
            {
                "name": "Indian Institute of Technology Bombay",
                "acronym": "IIT-B",
                "state_id": "s1",
                "district": "Mumbai",
                "city": "Mumbai",
                "established_year": 1958,
                "college_type": "Government",
                "website": "https://www.iitb.ac.in",
                "affiliation": "Deemed University",
                "placement_rate": 99.5,
                "average_package": 28.5,
                "student_count": 7000,
                "faculty_count": 500,
            },
            {
                "name": "Indian Institute of Technology Delhi",
                "acronym": "IIT-D",
                "state_id": "s4",
                "district": "Delhi",
                "city": "New Delhi",
                "established_year": 1961,
                "college_type": "Government",
                "website": "https://www.iitd.ac.in",
                "affiliation": "Deemed University",
                "placement_rate": 99.0,
                "average_package": 26.0,
                "student_count": 6500,
                "faculty_count": 480,
            },
        ]

        async with pool.acquire() as conn:
            async with conn.cursor() as cur:
                for inst in institutions:
                    query = """
                        INSERT INTO institutions 
                        (id, name, acronym, state_id, district, city, established_year, 
                         college_type, website, affiliation, placement_rate, average_package,
                         student_count, faculty_count, ranking_score, rank_position)
                        SELECT %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
                        WHERE NOT EXISTS (SELECT 1 FROM institutions WHERE name = %s)
                    """
                    import uuid

                    inst_id = str(uuid.uuid4())
                    await cur.execute(
                        query,
                        (
                            inst_id,
                            inst["name"],
                            inst["acronym"],
                            inst["state_id"],
                            inst["district"],
                            inst["city"],
                            inst["established_year"],
                            inst["college_type"],
                            inst["website"],
                            inst["affiliation"],
                            inst["placement_rate"],
                            inst["average_package"],
                            inst["student_count"],
                            inst["faculty_count"],
                            1000.0,
                            len(institutions) + 1,
                            inst["name"],
                        ),
                    )
                    logger.info("seeded_institution", name=inst["name"])

        logger.info("database_seeding_completed")

    except Exception as e:
        logger.error("seeding_failed", error=str(e))
        raise
    finally:
        await close_pool()


if __name__ == "__main__":
    asyncio.run(seed_database())
