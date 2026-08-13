from uuid import UUID
from sqlalchemy import select
from sqlalchemy.sql.base import ExecutableOption
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import BaseRepository
from app.features.templates.models import TemplateField
from .models import Item, ItemField

class ItemRepository(BaseRepository[Item]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Item)

    async def get_by_path(self, path: str) -> Item | None:
        stmt = select(Item).where(Item.path == path)
        result = await self.db.scalar(stmt)
        return result

    async def get_children(self, item_id: UUID | None, *options: ExecutableOption) -> list[Item]:
        stmt = select(Item).where(Item.parent_id == item_id)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def has_sibling_with_name(self, item: Item, new_name: str, parent_id: UUID | None) -> bool:
        stmt = (
                select(Item.id)
                .where(
                    Item.parent_id == (parent_id or item.parent_id),
                    Item.name == new_name,
                    Item.id != item.id
                )
                .limit(1)
            )
        result = await self.db.scalar(stmt)
        return result is not None

    async def get_descendants(self, item_path: str) -> list[Item]:
        stmt = (
            select(Item)
            .where(
                Item.path.like(f"{item_path}/%")
            )
            .order_by(Item.path)
        )
        result = await self.db.scalars(stmt)
        return list(result.all())

    async def is_name_available(self, parent_id: UUID, name: str) -> bool:
        """Returns true if name is available or else False."""
        stmt = (
            select(Item.name)
            .where(
                Item.parent_id == parent_id,
                Item.name == name
            )
            .limit(1)
        )
        result = await self.db.scalar(stmt)
        return result is None

class ItemFieldRepository(BaseRepository[ItemField]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, ItemField)

    async def get_by_item_id(self, item_id: UUID, *options: ExecutableOption) -> list[ItemField]:
        stmt = (select(ItemField)
                .join(ItemField.template_field)
                .where(ItemField.item_id == item_id)
                .order_by(TemplateField.sort_order))
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
