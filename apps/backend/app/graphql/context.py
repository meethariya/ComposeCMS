from strawberry.fastapi import BaseContext
from sqlalchemy.ext.asyncio import AsyncSession
from typing import AsyncGenerator

from app.db import AsyncSessionLocal
from app.core.services import ServiceFactory


class Context(BaseContext):
    """Context class for all GraphQL resolvers.
    This class is used to pass the database session to the resolvers."""

    def __init__(self, db: AsyncSession):
        super().__init__()
        self.db = db
        self.services = ServiceFactory(db)

async def get_context() -> AsyncGenerator[Context, None]:
    async with AsyncSessionLocal() as session:
        yield Context(session)
