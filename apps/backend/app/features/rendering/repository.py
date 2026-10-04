from uuid import UUID

from sqlalchemy import delete, exists, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload
from sqlalchemy.sql.base import ExecutableOption

from app.db import BaseRepository

from .models import Rendering, RenderingPlaceholder


class RenderingRepository(BaseRepository[Rendering]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Rendering)

    async def get_by_node_id(self, node_id: UUID, *options: ExecutableOption) -> Rendering | None:
        stmt = select(self.model).where(self.model.node_id == node_id)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_by_component_name(
        self, component_name: str, *options: ExecutableOption
    ) -> Rendering | None:
        stmt = select(self.model).where(self.model.component_name == component_name)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def is_component_name_available(self, name: str) -> bool:
        stmt = select(exists().where(self.model.component_name == name))
        return not (await self.db.scalar(stmt))

    async def get_by_ids(self, rendering_ids: list[UUID]) -> list[Rendering]:
        result = await self.db.execute(
            select(self.model)
            .where(self.model.id.in_(rendering_ids))
            .options(joinedload(self.model.node))
        )
        return list(result.scalars().unique().all())

    async def get_by_node_ids(self, rendering_node_ids: list[UUID]) -> list[Rendering]:
        result = await self.db.execute(
            select(self.model)
            .where(self.model.node_id.in_(rendering_node_ids))
            .options(joinedload(self.model.node))
        )
        return list(result.scalars().unique().all())

    async def replace_placeholders(self, rendering_id: UUID, placeholder_ids: list[UUID]) -> None:
        # remove all placeholders
        stmt = delete(RenderingPlaceholder).where(RenderingPlaceholder.rendering_id == rendering_id)
        await self.db.execute(stmt)

        # add new ones
        self.db.add_all(
            [
                RenderingPlaceholder(
                    rendering_id=rendering_id,
                    placeholder_id=p_id,
                )
                for p_id in placeholder_ids
            ]
        )

    async def placeholder_by_id_and_rendering_id(self, placeholder_id: UUID, rendering_id: UUID):
        stmt = (
            select(RenderingPlaceholder)
            .where(
                RenderingPlaceholder.placeholder_id == placeholder_id,
                RenderingPlaceholder.rendering_id == rendering_id,
            )
            .options(joinedload(RenderingPlaceholder.placeholder))
        )

        result = (await self.db.execute(stmt)).one_or_none()
        if result is None:
            return None

        rendering_placeholder = result.tuple()[0]
        return rendering_placeholder.placeholder
