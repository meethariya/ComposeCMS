from uuid import UUID

from sqlalchemy import select
from sqlalchemy.sql.base import ExecutableOption
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repository import BaseRepository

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
