from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.base import ExecutableOption

from app.db import BaseRepository
from app.features.nodes.models import Node

from .models import Site


class SiteRepository(BaseRepository[Site]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Site)

    async def get_by_node_id(self, node_id: UUID, *options: ExecutableOption) -> Site | None:
        stmt = select(self.model).where(self.model.node_id == node_id)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_by_path(self, path: str, *options: ExecutableOption) -> Site | None:
        stmt = select(self.model).join(self.model.node).where(Node.path == path)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return result.scalars().first()
