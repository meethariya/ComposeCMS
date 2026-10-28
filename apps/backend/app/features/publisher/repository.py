from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.base import ExecutableOption

from app.db.repository import EdgeBaseRepository

from .models import PublishedItem, PublishedPage


class PublishedPageRepository(EdgeBaseRepository[PublishedPage]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, PublishedPage)

    async def get_by_path(self, path: str, *options: ExecutableOption) -> None | PublishedPage:
        stmt = select(self.model).where(self.model.path == path)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)

        row = result.one_or_none()
        if row is None:
            return None

        return row.tuple()[0]

    async def get_by_item_id(self, id: UUID, *options: ExecutableOption) -> None | PublishedPage:
        stmt = select(self.model).where(self.model.item_id == id)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)

        row = result.one_or_none()
        if row is None:
            return None

        return row.tuple()[0]


class PublishedItemRepository(EdgeBaseRepository[PublishedItem]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, PublishedItem)

    async def get_all_by_item_ids(
        self, ids: list[UUID], *options: ExecutableOption
    ) -> list[PublishedItem | None]:
        stmt = select(self.model).where(self.model.item_id.in_(ids))
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        items_by_id = {item.item_id: item for item in result.scalars().unique().all()}

        return [items_by_id.get(item_id) for item_id in ids]

    async def get_by_path(self, path: str, *options: ExecutableOption) -> None | PublishedItem:
        stmt = select(self.model).where(self.model.path == path)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)

        row = result.one_or_none()
        if row is None:
            return None

        return row.tuple()[0]

    async def get_by_item_id(self, id: UUID, *options: ExecutableOption) -> None | PublishedItem:
        stmt = select(self.model).where(self.model.item_id == id)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)

        row = result.one_or_none()
        if row is None:
            return None

        return row.tuple()[0]
