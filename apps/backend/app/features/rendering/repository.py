from uuid import UUID
from sqlalchemy import exists, select
from sqlalchemy.sql.base import ExecutableOption
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.db import BaseRepository
from .models import Rendering

class RenderingRepository(BaseRepository[Rendering]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Rendering)

    async def get_by_node_id(self, node_id: UUID, *options: ExecutableOption) -> Rendering | None:
        stmt = select(self.model).where(self.model.node_id == node_id)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def is_component_name_available(self, name: str) -> bool:
        stmt = select(exists().where(self.model.component_name == name))
        return not (await self.db.scalar(stmt))

    async def get_by_ids(self, rendering_ids: list[UUID]) -> list[Rendering]:
        result = await self.db.execute(
            select(self.model)
            .where(self.model.id.in_(rendering_ids))
            .options(joinedload(self.model.node))
        )
        return list(result.scalars().unique().all())

    async def get_by_node_ids(self, rendering_node_ids: list[UUID]) -> list[Rendering]:
        result = await self.db.execute(
            select(self.model)
            .where(self.model.node_id.in_(rendering_node_ids))
            .options(joinedload(self.model.node))
        )
        return list(result.scalars().unique().all())
