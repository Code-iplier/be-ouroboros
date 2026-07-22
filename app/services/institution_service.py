"""Institution management service."""

from typing import Any, Dict, Optional, Tuple

from fastapi import HTTPException, status

from app.core.database import get_pool
from app.core.logging import get_logger
from app.repositories.institution_repo import InstitutionRepository
from app.utils.exceptions import NotFoundError

logger = get_logger(__name__)


class InstitutionService:
    """Institution business logic."""

    def __init__(self, repo: Optional[InstitutionRepository] = None) -> None:
        self._repo = repo

    @property
    def repo(self) -> InstitutionRepository:
        if self._repo is None:
            self._repo = InstitutionRepository(get_pool())
        return self._repo

    async def create_institution(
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
    ) -> Dict[str, Any]:
        """Create a new institution."""
        institution = await self.repo.create(
            name=name,
            state_id=state_id,
            district=district,
            city=city,
            established_year=established_year,
            college_type=college_type,
            acronym=acronym,
            website=website,
            affiliation=affiliation,
            university_name=university_name,
            placement_rate=placement_rate,
            average_package=average_package,
            student_count=student_count,
            faculty_count=faculty_count,
        )

        logger.info("institution_created_service", institution_id=institution["id"], name=name)
        return institution

    async def get_institution(self, institution_id: str) -> Dict[str, Any]:
        """Get institution details."""
        institution = await self.repo.get_by_id(institution_id)
        if not institution:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Institution not found")
        return institution

    async def list_by_state(
        self,
        state_id: str,
        limit: int = 50,
        offset: int = 0,
        sort_by: str = "rank_position",
    ) -> Tuple[list[Dict[str, Any]], Dict[str, Any]]:
        """List institutions by state with pagination."""
        institutions, total = await self.repo.list_by_state(
            state_id=state_id,
            limit=min(limit, 100),
            offset=offset,
            sort_by=sort_by,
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

        return institutions, pagination

    async def search_institutions(
        self,
        query: str,
        limit: int = 50,
        offset: int = 0,
    ) -> Tuple[list[Dict[str, Any]], Dict[str, Any]]:
        """Search institutions by name/acronym."""
        institutions, total = await self.repo.search(
            query_text=query,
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

        return institutions, pagination

    async def update_institution(
        self,
        institution_id: str,
        name: Optional[str] = None,
        acronym: Optional[str] = None,
        university_name: Optional[str] = None,
        placement_rate: Optional[float] = None,
        average_package: Optional[float] = None,
        student_count: Optional[int] = None,
        faculty_count: Optional[int] = None,
    ) -> Dict[str, Any]:
        """Update institution."""
        institution = await self.repo.get_by_id(institution_id)
        if not institution:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Institution not found")

        updated = await self.repo.update(
            institution_id=institution_id,
            name=name,
            acronym=acronym,
            university_name=university_name,
            placement_rate=placement_rate,
            average_package=average_package,
            student_count=student_count,
            faculty_count=faculty_count,
        )

        logger.info("institution_updated_service", institution_id=institution_id)
        return updated

    async def delete_institution(self, institution_id: str) -> None:
        """Delete institution (soft delete)."""
        institution = await self.repo.get_by_id(institution_id)
        if not institution:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Institution not found")

        await self.repo.soft_delete(institution_id)
        logger.info("institution_deleted_service", institution_id=institution_id)
