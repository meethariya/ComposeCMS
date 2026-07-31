from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core import settings

_engine = create_engine(str(settings.database_url))
SessionLocal = sessionmaker(bind=_engine)