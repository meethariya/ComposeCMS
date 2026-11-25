from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import AsyncSessionLocal, EdgeAsyncSessionLocal


async def create_db_session() -> AsyncGenerator[AsyncSession]:
    async with AsyncSessionLocal() as neon_db:
        yield neon_db


async def create_edge_session() -> AsyncGenerator[AsyncSession]:
    async with EdgeAsyncSessionLocal() as edge_db:
        yield edge_db
