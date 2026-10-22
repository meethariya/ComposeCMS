from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.sql.base import ExecutableOption

from .base import Base, EdgeBase


class BaseRepository[ModelType: Base]:
    def __init__(self, db: AsyncSession, model: type[ModelType]):
        self.db = db
        self.model = model

    async def create(self, obj: ModelType) -> ModelType:
        self.db.add(obj)
        await self.db.flush()
        await self.db.refresh(obj)
        return obj

    async def create_all(
        self, objs: list[ModelType], is_refresh_required: bool = False
    ) -> list[ModelType]:
        self.db.add_all(objs)
        await self.db.flush()

        if is_refresh_required:
            [await self.db.refresh(item) for item in objs]

        return objs

    async def get_by_id(self, obj_id: UUID, *options: ExecutableOption) -> ModelType | None:
        stmt = select(self.model).where(self.model.id == obj_id)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_all(self, *options: ExecutableOption) -> list[ModelType]:
        stmt = select(self.model)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def delete(self, obj: ModelType) -> None:
        await self.db.delete(obj)

    async def update(self, obj: ModelType) -> ModelType:
        await self.db.merge(obj)
        await self.db.flush()
        await self.db.refresh(obj)
        return obj


class EdgeBaseRepository[ModelType: EdgeBase]:
    def __init__(self, db: AsyncSession, model: type[ModelType]):
        self.db = db
        self.model = model

    async def create(self, obj: ModelType) -> ModelType:
        self.db.add(obj)
        await self.db.flush()
        await self.db.refresh(obj)
        return obj

    async def create_all(
        self, objs: list[ModelType], is_refresh_required: bool = False
    ) -> list[ModelType]:
        self.db.add_all(objs)
        await self.db.flush()

        if is_refresh_required:
            [await self.db.refresh(item) for item in objs]

        return objs

    async def get_by_id(self, obj_id: UUID, *options: ExecutableOption) -> ModelType | None:
        stmt = select(self.model).where(self.model.id == obj_id)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_all(self, *options: ExecutableOption) -> list[ModelType]:
        stmt = select(self.model)
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def delete(self, obj: ModelType) -> None:
        await self.db.delete(obj)

    async def update(self, obj: ModelType) -> ModelType:
        await self.db.merge(obj)
        await self.db.flush()
        await self.db.refresh(obj)
        return obj
