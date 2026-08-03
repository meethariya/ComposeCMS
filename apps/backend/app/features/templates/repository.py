from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.db import BaseRepository
from .models import Template, TemplateField, FieldType

class TemplateRepository(BaseRepository[Template]):

    def __init__(self, db: AsyncSession):
        super().__init__(db, Template)

class TemplateFieldRepository(BaseRepository[TemplateField]):

    def __init__(self, db: AsyncSession):
        super().__init__(db, TemplateField)

    async def get_by_template_id(self, template_id: UUID) -> list[TemplateField]:
        result = await self.db.execute(
            select(self.model)
                .where(self.model.template_id == template_id)
                .options(joinedload(self.model.field_type))
        )
        return list(result.scalars().all())

class FieldTypeRepository(BaseRepository[FieldType]):

    def __init__(self, db: AsyncSession):
        super().__init__(db, FieldType)
