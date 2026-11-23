from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import AsyncSessionLocal


async def create_db_session() -> AsyncGenerator[AsyncSession]:
    async with AsyncSessionLocal() as neon_db:
        yield neon_db
