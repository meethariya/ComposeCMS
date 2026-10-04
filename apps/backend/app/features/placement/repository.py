from uuid import UUID

from sqlalchemy import select, update, case
from sqlalchemy.sql.base import ExecutableOption
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repository import BaseRepository
from app.core.validators import PLACEMENT_SORT_GAP

from .models import Placement

class PlacementRepository(BaseRepository[Placement]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Placement)

    async def get_by_item_id(self, item_id: UUID, *options: ExecutableOption) -> list[Placement]:
        stmt = (
            select(self.model)
            .where(self.model.item_id == item_id)
            .order_by(self.model.sort_order)
        )
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)

        return list(result.scalars().all())

    async def get_by_item_id_and_key(self, item_id: UUID, key: str, descending: bool ,*options: ExecutableOption) -> Placement | None:
        stmt = (
            select(self.model)
            .where(
                self.model.item_id == item_id,
                self.model.placeholder_key == key
            )
            .order_by(self.model.sort_order.desc() if descending else self.model.sort_order)
            .limit(1)
        )
        if options:
            stmt = stmt.options(*options)
        result = await self.db.scalar(stmt)
        return result

    async def get_all_by_item_id_and_key(self, item_id: UUID, key: str, *options: ExecutableOption) -> list[Placement]:
        stmt = (
            select(self.model)
            .where(
                self.model.item_id == item_id,
                self.model.placeholder_key == key
            )
            .order_by(self.model.sort_order)
        )
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return list(result.scalars().unique().all())

    async def rebalance(self, item_id: UUID, placeholder_key: str) -> list[Placement]:
        placements = await self.get_all_by_item_id_and_key(item_id, placeholder_key)

        if not placements:
            return []

        # Move all existing sort orders out of the normal range.
        temporary_offset = max(p.sort_order for p in placements) + PLACEMENT_SORT_GAP

        tmp_stmt = (
            update(self.model)
            .where(
                self.model.item_id == item_id,
                self.model.placeholder_key == placeholder_key
            )
            .values(sort_order = self.model.sort_order + temporary_offset)
        )
        await self.db.execute(tmp_stmt)

        sort_order_case = case(
            {
                placement.id: (index + 1) * PLACEMENT_SORT_GAP
                for index, placement in enumerate(placements)
            },
            value=self.model.id
        )

        final_stmt = (
            update(self.model)
            .where(
                self.model.item_id == item_id,
                self.model.placeholder_key == placeholder_key
            )
            .values(sort_order = sort_order_case)
        )
        await self.db.execute(final_stmt)

        return await self.get_all_by_item_id_and_key(
            item_id,
            placeholder_key,
        )

    async def get_first_after_sort_order(self, item_id: UUID, key:str, sort_order: int, *options: ExecutableOption) -> Placement | None:
        stmt = (
            select(self.model)
            .where(
                self.model.item_id == item_id,
                self.model.placeholder_key == key,
                self.model.sort_order > sort_order
            )
            .order_by(self.model.sort_order)
            .limit(1)
        )
        if options:
            stmt = stmt.options(*options)
        result = await self.db.scalar(stmt)
        return result

    async def get_by_item_id_and_key_and_sort(
            self,
            item_id: UUID,
            key: str,
            sort_order: int,
            *options: ExecutableOption
        ) -> Placement | None:
        stmt = (
            select(self.model)
            .where(*(
                self.model.item_id == item_id,
                self.model.placeholder_key == key,
                self.model.sort_order == sort_order
            ))
        )
        if options:
            stmt = stmt.options(*options)
        result = (await self.db.execute(stmt)).one_or_none()
        if result is None:
            return None
        return result[0]
