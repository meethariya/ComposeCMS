from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload
from sqlalchemy.sql.base import ExecutableOption

from app.db import BaseRepository

from .models import Layout, LayoutPlaceholder


class LayoutRepository(BaseRepository[Layout]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Layout)

    async def get_by_node_id(self, node_id: UUID, *options: ExecutableOption) -> Layout | None:
        stmt = select(self.model).where(self.model.node_id == node_id)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_by_ids(self, Layout_ids: list[UUID]) -> list[Layout]:
        result = await self.db.execute(
            select(self.model)
            .where(self.model.id.in_(Layout_ids))
            .options(joinedload(self.model.node))
        )
        layouts_by_id = {layout.id: layout for layout in result.scalars().unique().all()}
        return [layouts_by_id[id] for id in Layout_ids if id in layouts_by_id]

    async def get_by_node_ids(self, Layout_node_ids: list[UUID]) -> list[Layout]:
        result = await self.db.execute(
            select(self.model)
            .where(self.model.node_id.in_(Layout_node_ids))
            .options(joinedload(self.model.node))
        )
        layouts_by_node_id = {layout.node_id: layout for layout in result.scalars().unique().all()}
        return [
            layouts_by_node_id[node_id]
            for node_id in Layout_node_ids
            if node_id in layouts_by_node_id
        ]

    async def replace_placeholders(self, layout_id: UUID, placeholder_ids: list[UUID]) -> None:
        # remove all placeholders
        stmt = delete(LayoutPlaceholder).where(LayoutPlaceholder.layout_id == layout_id)
        await self.db.execute(stmt)

        # add new ones
        self.db.add_all(
            [
                LayoutPlaceholder(layout_id=layout_id, placeholder_id=p_id, sort_order=index)
                for index, p_id in enumerate(placeholder_ids)
            ]
        )
