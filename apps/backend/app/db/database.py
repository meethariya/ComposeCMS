from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.core import settings

_engine = create_async_engine(str(settings.database_url), echo=True)
AsyncSessionLocal = async_sessionmaker(bind=_engine, expire_on_commit=False)
