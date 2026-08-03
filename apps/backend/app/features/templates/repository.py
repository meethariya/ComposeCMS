from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.db import BaseRepository
from .models import Template, TemplateField, FieldType, TemplateBaseTemplates

class TemplateRepository(BaseRepository[Template]):

    def __init__(self, db: AsyncSession):
        super().__init__(db, Template)

    async def get_by_ids(self, template_ids: list[UUID]) -> list[Template]:
        result = await self.db.execute(
            select(self.model)
            .where(self.model.id.in_(template_ids))
            .options(joinedload(self.model.fields).joinedload(TemplateField.field_type))
        )
        return list(result.scalars().unique().all())

    async def get_all_inherited_fields(
        self,
        template_id: UUID,
    ) -> list[TemplateField]:
        template_tree = (
            select(Template.id.label("template_id"))
            .where(Template.id == template_id)
            .cte(name="template_tree", recursive=True)
        )

        template_tree = template_tree.union_all(
            select(TemplateBaseTemplates.base_template_id)
            .join(
                template_tree,
                TemplateBaseTemplates.template_id == template_tree.c.template_id,
            )
        )

        stmt = (
            select(TemplateField)
            .join(
                template_tree,
                TemplateField.template_id == template_tree.c.template_id,
            )
            .options(joinedload(TemplateField.field_type))
            .order_by(TemplateField.sort_order)
        )

        result = await self.db.scalars(stmt)
        return list(result.unique().all())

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
