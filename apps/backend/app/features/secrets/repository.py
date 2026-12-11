from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import BaseRepository

from .models import Secret


class SecretRepository(BaseRepository[Secret]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, Secret)

    async def get_by_key(self, key: str) -> Secret | None:
        """Get a secret by its key."""
        query = select(self.model).where(self.model.key == key)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def delete_by_key(self, key: str) -> None:
        """Delete a secret by its key."""
        query = delete(self.model).where(self.model.key == key)
        await self.db.execute(query)
