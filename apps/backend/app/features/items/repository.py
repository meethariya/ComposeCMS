from uuid import UUID
from sqlalchemy import select
from sqlalchemy.sql.base import ExecutableOption
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import BaseRepository
from app.features.templates.models import TemplateField
from app.features.nodes.models import Node
from .models import Item, ItemField

class ItemRepository(BaseRepository[Item]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Item)

    async def get_by_node_id(self, node_id: UUID, *options: ExecutableOption) -> Item | None:
        stmt = (
            select(Item)
            .where(
                Node.id == node_id
            )
        )
        if options:
            stmt.options(*options)
        result = await self.db.execute(stmt)
        return result.scalars().first()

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
