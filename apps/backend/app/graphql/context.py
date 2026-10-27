from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession
from strawberry.fastapi import BaseContext

from app.db import AsyncSessionLocal, EdgeAsyncSessionLocal

from .services import EdgeServiceFactory, ServiceFactory


class Context(BaseContext):
    """Context class for all GraphQL resolvers.
    This class is used to pass the database session to the resolvers."""

    def __init__(self, db: AsyncSession, edge_db: AsyncSession):
        super().__init__()
        self.db = db
        self.services = ServiceFactory(db)
        self.edge_services = EdgeServiceFactory(edge_db)


class EdgeContext(BaseContext):
    """Context class for edgeresolvers.
    This class is used to pass the database session to the resolvers."""

    def __init__(self, db: AsyncSession):
        super().__init__()
        self.db = db
        self.services = EdgeServiceFactory(db)


async def get_context() -> AsyncGenerator[Context]:
    async with AsyncSessionLocal() as neon_db, EdgeAsyncSessionLocal() as edge_db:
        yield Context(neon_db, edge_db)


async def get_edge_context() -> AsyncGenerator[EdgeContext]:
    async with EdgeAsyncSessionLocal() as session:
        yield EdgeContext(session)
