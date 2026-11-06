from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.base import ExecutableOption

from app.db import BaseRepository
from app.features.nodes.models import Node

from .models import Item, ItemField


class ItemRepository(BaseRepository[Item]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Item)

    async def get_by_node_id(self, node_id: UUID, *options: ExecutableOption) -> Item | None:
        stmt = select(Item).where(self.model.node_id == node_id)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_all_by_ids(
        self, ids: list[UUID], *options: ExecutableOption
    ) -> list[Item | None]:
        stmt = select(Item).where(self.model.id.in_(ids))

        if options:
            stmt = stmt.options(*options)

        result = await self.db.execute(stmt)
        items_by_id = {item.id: item for item in result.scalars().unique().all()}

        return [items_by_id.get(item_id) for item_id in ids]

    async def get_all_by_node_ids(
        self, ids: list[UUID], *options: ExecutableOption
    ) -> list[Item | None]:
        stmt = select(Item).where(self.model.node_id.in_(ids))

        if options:
            stmt = stmt.options(*options)

        result = await self.db.execute(stmt)
        items_by_id = {item.id: item for item in result.scalars().unique().all()}

        return [items_by_id.get(item_id) for item_id in ids]

    async def get_by_template_id(self, template_id: UUID, *options: ExecutableOption) -> list[Item]:
        stmt = select(self.model).where(self.model.template_id == template_id)
        if options:
            stmt = stmt.options(*options)

        result = await self.db.execute(stmt)
        return list(result.scalars().unique().all())

    async def get_descendants(self, item_path: str, *options: ExecutableOption) -> list[Item]:
        stmt = (
            select(Item)
            .join(Node, Item.node_id == Node.id)
            .where(Node.path.like(f"{item_path}/%"))
            .order_by(Node.path, Node.sort_order)
        )
        if options:
            stmt = stmt.options(*options)

        result = await self.db.execute(stmt)
        return list(result.scalars().unique().all())


class ItemFieldRepository(BaseRepository[ItemField]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, ItemField)

    async def get_by_item_id(self, item_id: UUID, *options: ExecutableOption) -> list[ItemField]:
        stmt = select(ItemField).join(ItemField.template_field).where(self.model.item_id == item_id)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return list(result.scalars().unique().all())

    async def get_by_item_id_and_template_field_id(
        self, item_id: UUID, template_field_id: UUID, *options: ExecutableOption
    ) -> ItemField | None:
        stmt = select(ItemField).where(
            self.model.item_id == item_id, self.model.template_field_id == template_field_id
        )
        if options:
            stmt = stmt.options(*options)
        result = (await self.db.execute(stmt)).one_or_none()
        if result is None:
            return None

        return result.tuple()[0]
