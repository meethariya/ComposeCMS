from sqlalchemy.ext.asyncio import AsyncSession

from app.db.repository import BaseRepository

from .models import FieldType

class FieldTypeRepository(BaseRepository[FieldType]):

    def __init__(self, db: AsyncSession):
        super().__init__(db, FieldType)
