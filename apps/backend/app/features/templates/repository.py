from sqlalchemy.ext.asyncio import AsyncSession

from app.db import BaseRepository
from .models import Template, TemplateField, FieldType

class TemplateRepository(BaseRepository[Template]):

    def __init__(self, db: AsyncSession):
        super().__init__(db, Template)

class TemplateFieldRepository(BaseRepository[TemplateField]):

    def __init__(self, db: AsyncSession):
        super().__init__(db, TemplateField)

class FieldTypeRepository(BaseRepository[FieldType]):

    def __init__(self, db: AsyncSession):
        super().__init__(db, FieldType)
