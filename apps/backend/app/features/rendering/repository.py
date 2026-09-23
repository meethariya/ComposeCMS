from uuid import UUID
from sqlalchemy import delete, exists, select
from sqlalchemy.sql.base import ExecutableOption
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.db import BaseRepository
from .models import Rendering, RenderingPlaceholder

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

    async def replace_placeholders(self, rendering_id: UUID, placeholder_ids: list[UUID]) -> None:
        # remove all placeholders
        stmt = delete(RenderingPlaceholder).where(RenderingPlaceholder.rendering_id == rendering_id)
        await self.db.execute(stmt)

        # add new ones
        self.db.add_all([
            RenderingPlaceholder(
                rendering_id=rendering_id,
                placeholder_id=p_id,
            )
            for p_id in placeholder_ids
        ])
