from uuid import UUID
from sqlalchemy import delete, exists, select
from sqlalchemy.sql.base import ExecutableOption
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import BaseRepository
from .models import Placeholder, PlaceholderAllowedRendering

class PlaceholderRepository(BaseRepository[Placeholder]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Placeholder)

    async def get_by_node_id(self, node_id: UUID, *options: ExecutableOption) -> Placeholder | None:
        stmt = select(self.model).where(self.model.node_id == node_id)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def is_key_available(self, key: str) -> bool:
        stmt = select(exists().where(self.model.key == key))
        return not (await self.db.scalar(stmt))

    async def replace_allowed_renderings(self, placeholder_id: UUID, rendering_ids: list[UUID]) -> None:
        # remove all allowed renderings
        stmt = delete(PlaceholderAllowedRendering).where(PlaceholderAllowedRendering.placeholder_id == placeholder_id)
        await self.db.execute(stmt)

        # add new ones
        self.db.add_all([
            PlaceholderAllowedRendering(
                placeholder_id=placeholder_id,
                rendering_id=r_id,
                sort_order = index
            )
            for index, r_id in enumerate(rendering_ids)
        ])
