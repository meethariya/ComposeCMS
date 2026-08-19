from uuid import UUID
from sqlalchemy import exists, select, delete
from sqlalchemy.sql.base import ExecutableOption
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.db import BaseRepository
from .models import Template, TemplateField, FieldType, TemplateBaseTemplates

class TemplateRepository(BaseRepository[Template]):

    def __init__(self, db: AsyncSession):
        super().__init__(db, Template)

    async def get_by_node_id(self, node_id: UUID, *options: ExecutableOption) -> Template | None:
        stmt = (
            select(Template)
            .where(self.model.node_id == node_id)
        )
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_by_ids(self, template_ids: list[UUID]) -> list[Template]:
        result = await self.db.execute(
            select(self.model)
            .where(self.model.id.in_(template_ids))
            .options(joinedload(self.model.fields))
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
        )

        result = await self.db.scalars(stmt)
        return list(result.unique().all())

    async def remove_base_templates(self, template_id: UUID, base_template_ids: list[UUID]) -> None:
        stmt = delete(TemplateBaseTemplates).where(
            TemplateBaseTemplates.template_id == template_id,
            TemplateBaseTemplates.base_template_id.in_(base_template_ids),
        )
        await self.db.execute(stmt)

    async def add_base_templates(self, template_id: UUID, base_template_ids: list[UUID]) -> None:
        self.db.add_all(
            TemplateBaseTemplates(
                template_id=template_id,
                base_template_id=base_id,
            )
            for base_id in base_template_ids
        )

    async def has_inheritance_cycle(
        self,
        template_id: UUID,
        base_template_ids: list[UUID],
    ) -> bool:
        template_tree = (
            select(Template.id.label("template_id"))
            .where(Template.id.in_(base_template_ids))
            .cte(name="template_tree", recursive=True)
        )

        template_tree = template_tree.union_all(
            select(TemplateBaseTemplates.base_template_id)
            .join(
                template_tree,
                TemplateBaseTemplates.template_id == template_tree.c.template_id,
            )
        )

        stmt = select(
            exists().where(
                template_tree.c.template_id == template_id
            )
        )

        result = await self.db.scalar(stmt)

        return bool(result)

class TemplateFieldRepository(BaseRepository[TemplateField]):

    def __init__(self, db: AsyncSession):
        super().__init__(db, TemplateField)

    async def get_by_node_id(self, node_id: UUID, *options: ExecutableOption) -> TemplateField | None:
        stmt = (
            select(TemplateField)
            .where(self.model.node_id == node_id)
        )
        if options:
            stmt = stmt.options(*options)
        result = await self.db.execute(stmt)
        return result.scalars().first()

    async def get_by_template_id(self, template_id: UUID) -> list[TemplateField]:
        result = await self.db.execute(
            select(self.model)
                .where(self.model.template_id == template_id)
        )
        return list(result.scalars().all())

class FieldTypeRepository(BaseRepository[FieldType]):

    def __init__(self, db: AsyncSession):
        super().__init__(db, FieldType)
