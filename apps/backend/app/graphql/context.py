from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession
from strawberry.fastapi import BaseContext

from app.db import AsyncSessionLocal

from .services import ServiceFactory


class Context(BaseContext):
    """Context class for all GraphQL resolvers.
    This class is used to pass the database session to the resolvers."""

    def __init__(self, db: AsyncSession):
        super().__init__()
        self.db = db
        self.services = ServiceFactory(db)


async def get_context() -> AsyncGenerator[Context]:
    async with AsyncSessionLocal() as session:
        yield Context(session)
