"""Cutoff rounds business logic."""

from typing import Any, Dict, Optional, Tuple

from fastapi import HTTPException, status

from app.core.database import get_pool
from app.core.logging import get_logger
from app.repositories.cutoff_repo import CutoffRepository

logger = get_logger(__name__)


class CutoffService:
    """Cutoff round business logic."""

    def __init__(self, cutoff_repo: Optional[CutoffRepository] = None) -> None:
        self._cutoff_repo = cutoff_repo

    @property
    def cutoff_repo(self) -> CutoffRepository:
        if self._cutoff_repo is None:
            self._cutoff_repo = CutoffRepository(get_pool())
        return self._cutoff_repo

    async def create_cutoff_round(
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
    ) -> Dict[str, Any]:
        """Create a new cutoff round entry."""
        cutoff = await self.cutoff_repo.create(
            college_course_id=college_course_id,
            year=year,
            round_number=round_number,
            round_name=round_name,
            rank_open=rank_open,
            rank_close=rank_close,
            rank_open_general=rank_open_general,
            rank_close_general=rank_close_general,
            rank_open_obc=rank_open_obc,
            rank_close_obc=rank_close_obc,
            rank_open_sc=rank_open_sc,
            rank_close_sc=rank_close_sc,
            rank_open_st=rank_open_st,
            rank_close_st=rank_close_st,
            rank_open_ews=rank_open_ews,
            rank_close_ews=rank_close_ews,
            source=source,
        )

        logger.info("cutoff_round_created_service", cutoff_id=cutoff["id"], college_course_id=college_course_id)
        return cutoff

    async def get_cutoff_round(self, cutoff_id: str) -> Dict[str, Any]:
        """Get a single cutoff round by ID."""
        cutoff = await self.cutoff_repo.get_by_id(cutoff_id)
        if not cutoff:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Cutoff round not found")
        return cutoff

    async def list_by_college_course(
        self,
        college_course_id: str,
        year: Optional[int] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> Tuple[list[Dict[str, Any]], Dict[str, Any]]:
        """List cutoff rounds for a college+course combo."""
        rounds, total = await self.cutoff_repo.list_by_college_course(
            college_course_id=college_course_id,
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

        return rounds, pagination

    async def list_by_college(
        self,
        college_id: str,
        year: Optional[int] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> Tuple[list[Dict[str, Any]], Dict[str, Any]]:
        """List all cutoff rounds for a college (across all courses)."""
        rounds, total = await self.cutoff_repo.list_by_college(
            college_id=college_id,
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

        return rounds, pagination

    async def update_cutoff_round(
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
    ) -> Dict[str, Any]:
        """Update a cutoff round."""
        existing = await self.cutoff_repo.get_by_id(cutoff_id)
        if not existing:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Cutoff round not found")

        updated = await self.cutoff_repo.update(
            cutoff_id=cutoff_id,
            rank_open=rank_open,
            rank_close=rank_close,
            rank_open_general=rank_open_general,
            rank_close_general=rank_close_general,
            rank_open_obc=rank_open_obc,
            rank_close_obc=rank_close_obc,
            rank_open_sc=rank_open_sc,
            rank_close_sc=rank_close_sc,
            rank_open_st=rank_open_st,
            rank_close_st=rank_close_st,
            rank_open_ews=rank_open_ews,
            rank_close_ews=rank_close_ews,
            source=source,
        )

        logger.info("cutoff_round_updated_service", cutoff_id=cutoff_id)
        return updated

    async def delete_cutoff_round(self, cutoff_id: str) -> None:
        """Soft delete a cutoff round."""
        existing = await self.cutoff_repo.get_by_id(cutoff_id)
        if not existing:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Cutoff round not found")

        await self.cutoff_repo.soft_delete(cutoff_id)
        logger.info("cutoff_round_deleted_service", cutoff_id=cutoff_id)
