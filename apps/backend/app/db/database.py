from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core import settings

_engine = create_async_engine(
    str(settings.database_url), echo=True if settings.environment == "dev" else False
)
AsyncSessionLocal = async_sessionmaker(bind=_engine, expire_on_commit=False)

_edge_engine = create_async_engine(
    str(settings.edge_database_url), echo=True if settings.environment == "dev" else False
)
EdgeAsyncSessionLocal = async_sessionmaker(bind=_edge_engine, expire_on_commit=False)
