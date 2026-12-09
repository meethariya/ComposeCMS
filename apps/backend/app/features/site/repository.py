from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.base import ExecutableOption

from app.db import BaseRepository
from app.features.nodes.models import Node

from .models import Site, SiteLocale


class SiteRepository(BaseRepository[Site]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Site)

    async def get_by_node_id(self, node_id: UUID, *options: ExecutableOption) -> Site | None:
        stmt = select(self.model).where(self.model.node_id == node_id)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_by_domain(self, domain: str) -> Site | None:
        stmt = select(self.model).where(self.model.domain == domain)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_by_path(self, path: str, *options: ExecutableOption) -> Site | None:
        stmt = select(self.model).join(self.model.node).where(Node.path == path)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return result.scalars().first()


class SiteLocaleRepository(BaseRepository[SiteLocale]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, SiteLocale)

    async def get_all_by_site(self, site_id: UUID) -> list[SiteLocale]:
        stmt = select(self.model).where(self.model.site_id == site_id)
        result = await self.db.execute(stmt)
        return list(result.scalars().unique().all())

    async def get_by_site_and_locale(self, site_id: UUID, locale_id: UUID) -> SiteLocale | None:
        stmt = select(self.model).where(
            self.model.site_id == site_id, self.model.locale_id == locale_id
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def remove_by_site_and_locale(self, site_id: UUID, locale_id: UUID) -> None:
        stmt = delete(self.model).where(
            self.model.site_id == site_id, self.model.locale_id == locale_id
        )
        await self.db.execute(stmt)
