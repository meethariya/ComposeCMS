from strawberry.fastapi import BaseContext
from sqlalchemy.orm import Session
from typing import AsyncGenerator

from app.db import SessionLocal


class Context(BaseContext):
    """Context class for all GraphQL resolvers. 
    This class is used to pass the database session to the resolvers."""

    def __init__(self, db: Session):
        super().__init__()
        self.db = db
        self.app_name = "ComposeCMS"

async def get_context() -> AsyncGenerator[Context, None]:
    db = SessionLocal()
    try:
        yield Context(db)
    finally:
        db.close()