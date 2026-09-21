from uuid import UUID
from sqlalchemy import select
from sqlalchemy.sql.base import ExecutableOption
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import BaseRepository
from .models import Rendering

class RenderingRepository(BaseRepository[Rendering]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Rendering)

    async def get_by_node_id(self, node_id: UUID, *options: ExecutableOption) -> Rendering | None:
        stmt = select(Rendering).where(self.model.node_id == node_id)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return result.scalars().first()
