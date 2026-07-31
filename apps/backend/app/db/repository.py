from typing import Generic, Type, TypeVar
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .base import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):

    def __init__(self, db: AsyncSession, model: Type[ModelType]):
        self.db = db
        self.model = model

    async def create(self, obj: ModelType) -> ModelType:
        self.db.add(obj)
        await self.db.flush()
        await self.db.refresh(obj)
        return obj

    async def get_by_id(self, obj_id: UUID) -> ModelType | None:
        result = await self.db.execute(select(self.model).where(self.model.id == obj_id))
        return result.scalars().first()

    async def get_all(self) -> list[ModelType]:
        result = await self.db.execute(select(self.model))
        return list(result.scalars().all())

    async def delete(self, obj: ModelType) -> None:
        await self.db.delete(obj)

    async def update(self, obj: ModelType) -> ModelType:
        await self.db.merge(obj)
        await self.db.flush()
        await self.db.refresh(obj)
        return obj
