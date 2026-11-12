from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import BaseRepository

from .models import Language, Locale


class LanguageRepository(BaseRepository[Language]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Language)

    async def get_by_code(self, code: str) -> Language | None:
        stmt = select(self.model).where(self.model.code == code)
        result = await self.db.execute(stmt)

        row = result.scalar_one_or_none()
        if row is None:
            return None

        return row


class LocaleRepository(BaseRepository[Locale]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Locale)

    async def get_by_code(self, code: str) -> Locale | None:
        stmt = select(self.model).where(self.model.code == code)
        result = await self.db.execute(stmt)

        row = result.scalar_one_or_none()
        if row is None:
            return None

        return row
