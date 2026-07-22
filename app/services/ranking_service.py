"""Ranking business logic."""

from typing import Any, Dict, Optional, Tuple

from fastapi import HTTPException, status

from app.core.database import get_pool
from app.core.logging import get_logger
from app.repositories.ranking_repo import RankingRepository

logger = get_logger(__name__)


class RankingService:
    """Ranking business logic."""

    def __init__(self, ranking_repo: Optional[RankingRepository] = None) -> None:
        self._ranking_repo = ranking_repo

    @property
    def ranking_repo(self) -> RankingRepository:
        if self._ranking_repo is None:
            self._ranking_repo = RankingRepository(get_pool())
        return self._ranking_repo

    async def create_ranking(
        self,
        institution_id: str,
        year: int,
        nirf_ranking: Optional[int] = None,
        qs_world_ranking: Optional[int] = None,
        toi_ranking: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Create a new ranking entry."""
        ranking = await self.ranking_repo.create(
            institution_id=institution_id,
            year=year,
            nirf_ranking=nirf_ranking,
            qs_world_ranking=qs_world_ranking,
            toi_ranking=toi_ranking,
        )

        logger.info("ranking_created_service", ranking_id=ranking["id"], institution_id=institution_id)
        return ranking

    async def get_ranking(self, ranking_id: str) -> Dict[str, Any]:
        """Get a single ranking entry."""
        ranking = await self.ranking_repo.get_by_id(ranking_id)
        if not ranking:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Ranking entry not found")
        return ranking

    async def list_by_institution(
        self,
        institution_id: str,
        year: Optional[int] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> Tuple[list[Dict[str, Any]], Dict[str, Any]]:
        """List ranking entries for an institution."""
        rankings, total = await self.ranking_repo.list_by_institution(
            institution_id=institution_id,
            year=year,
            limit=min(limit, 100),
            offset=offset,
        )

        pagination = {
            "total": total,
            "limit": limit,
            "offset": offset,
            "page": (offset // limit) + 1,
            "total_pages": (total + limit - 1) // limit,
            "has_next": (offset + limit) < total,
            "has_prev": offset > 0,
        }

        return rankings, pagination

    async def update_ranking(
        self,
        ranking_id: str,
        nirf_ranking: Optional[int] = None,
        qs_world_ranking: Optional[int] = None,
        toi_ranking: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Update a ranking entry."""
        existing = await self.ranking_repo.get_by_id(ranking_id)
        if not existing:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Ranking entry not found")

        updated = await self.ranking_repo.update(
            ranking_id=ranking_id,
            nirf_ranking=nirf_ranking,
            qs_world_ranking=qs_world_ranking,
            toi_ranking=toi_ranking,
        )

        logger.info("ranking_updated_service", ranking_id=ranking_id)
        return updated

    async def delete_ranking(self, ranking_id: str) -> None:
        """Soft delete a ranking entry."""
        existing = await self.ranking_repo.get_by_id(ranking_id)
        if not existing:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Ranking entry not found")

        await self.ranking_repo.soft_delete(ranking_id)
        logger.info("ranking_deleted_service", ranking_id=ranking_id)
