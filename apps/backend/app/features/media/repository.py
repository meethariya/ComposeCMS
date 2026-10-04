from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.base import ExecutableOption

from app.db import BaseRepository

from .models import Media


class MediaRepository(BaseRepository[Media]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Media)

    async def get_by_node_id(self, node_id: UUID, *options: ExecutableOption) -> Media | None:
        stmt = select(Media).where(self.model.node_id == node_id)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return result.scalars().first()
