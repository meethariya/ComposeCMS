from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.base import ExecutableOption

from app.db.repository import BaseRepository

from .models import PublishBatch, PublishJob


class PublishJobRepository(BaseRepository[PublishJob]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, PublishJob)

    async def get_by_item_id(self, item_id: UUID, *options: ExecutableOption) -> list[PublishJob]:
        stmt = (
            select(self.model).where(self.model.item_id == item_id).order_by(self.model.started_at)
        )
        if options:
            stmt = stmt.options(*options)

        result = await self.db.execute(stmt)

        return list(result.scalars().unique().all())

    async def get_by_batch_id(self, batch_id: UUID, *options: ExecutableOption) -> list[PublishJob]:
        stmt = (
            select(self.model)
            .where(self.model.batch_id == batch_id)
            .order_by(self.model.started_at)
        )
        if options:
            stmt = stmt.options(*options)

        result = await self.db.execute(stmt)

        return list(result.scalars().unique().all())


class PublishBatchRepository(BaseRepository[PublishBatch]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, PublishBatch)
