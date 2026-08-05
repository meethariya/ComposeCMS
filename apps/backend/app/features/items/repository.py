from uuid import UUID
from sqlalchemy import select
from sqlalchemy.sql.base import ExecutableOption
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import BaseRepository
from .models import Item, ItemField

class ItemRepository(BaseRepository[Item]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Item)

    async def get_children(self, item_id: UUID, *options: ExecutableOption) -> list[Item]:
        stmt = select(Item).where(Item.parent_id == item_id)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

class ItemFieldRepository(BaseRepository[ItemField]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, ItemField)

    async def get_by_item_id(self, item_id: UUID, *options: ExecutableOption) -> list[ItemField]:
        stmt = select(ItemField).where(ItemField.item_id == item_id)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
