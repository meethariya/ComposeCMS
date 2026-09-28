from uuid import UUID
from sqlalchemy import CTE, exists, literal, select, delete
from sqlalchemy.sql.base import ExecutableOption
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased, joinedload

from app.db import BaseRepository
from app.core.field_types.base import NodeType
from app.features.layout.models import Layout
from app.features.nodes.models import Node

from .models import Template, TemplateField, TemplateBaseTemplates

def _template_tree(template_id: UUID) -> CTE:
    template_tree = (
        select(
            Template.id.label("template_id"),
            literal(0).label("depth"),
            literal(0).label("inheritance_order")
        )
        .where(Template.id == template_id)
        .cte("template_tree", recursive=True)
    )

    template_tree = template_tree.union_all(
        select(
            TemplateBaseTemplates.base_template_id,
            template_tree.c.depth + 1,
            TemplateBaseTemplates.sort_order
        )
        .join(
            template_tree,
            TemplateBaseTemplates.template_id == template_tree.c.template_id,
        )
    )

    return template_tree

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
            .options(joinedload(self.model.node).joinedload(Node.children))
        )
        return list(result.scalars().unique().all())

    async def get_by_node_ids(self, template_node_ids: list[UUID]) -> list[Template]:
        result = await self.db.execute(
            select(self.model)
            .where(self.model.node_id.in_(template_node_ids))
            .options(joinedload(self.model.node).joinedload(Node.children))
        )
        return list(result.scalars().unique().all())

    async def replace_base_templates(self, template_id: UUID, base_template_ids: list[UUID]) -> None:
        # remove all base templates
        stmt = delete(TemplateBaseTemplates).where(TemplateBaseTemplates.template_id == template_id)
        await self.db.execute(stmt)

        # add new ones
        self.db.add_all([
            TemplateBaseTemplates(
                template_id=template_id,
                base_template_id=base_id,
                sort_order = index
            )
            for index, base_id in enumerate(base_template_ids)
        ])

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

    async def get_effective_groups(self, template_id: UUID) -> list[Node]:

        template_tree = _template_tree(template_id)

        stmt = (
            select(Node)
            .join(
                Template,
                Node.parent_id == Template.node_id
            )
            .join(
                template_tree,
                Template.id == template_tree.c.template_id
            )
            .where(
                Node.node_type == NodeType.TEMPLATE_FIELD_GROUP
            )
            .order_by(
                template_tree.c.depth,
                template_tree.c.inheritance_order,
                Node.sort_order
            )
        )

        result = await self.db.scalars(stmt)
        return list(result.unique().all())

    async def get_effective_layout(self, template_id: UUID) -> Layout | None:
        template_tree = _template_tree(template_id)

        stmt = (
            select(Layout)
            .join(Template, Layout.id == Template.layout_id)
            .join(template_tree, Template.id == template_tree.c.template_id)
            .where(Template.layout_id.is_not(None))
            .order_by(
                template_tree.c.depth,
                template_tree.c.inheritance_order,
            )
            .limit(1)
        )

        result = await self.db.scalars(stmt)
        return result.unique().first()

    async def is_inherited(self, template_id: UUID, parent_id: UUID) -> bool:
        template_tree = _template_tree(template_id)

        stmt = (
            select(template_tree.c.template_id)
            .where(template_tree.c.template_id == parent_id)
        )

        result = await self.db.scalar(stmt)

        return result is not None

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

    async def get_all_by_node_ids(self, node_ids: list[UUID], *options: ExecutableOption) -> list[TemplateField]:
        stmt = (
            select(TemplateField)
            .where(self.model.node_id.in_(node_ids))
        )
        if options:
            stmt = stmt.options(*options)

        result = await self.db.execute(stmt)
        return list(result.scalars().unique().all())

    async def get_effective_fields(self, template_id: UUID) -> list[TemplateField]:
        template_tree = _template_tree(template_id)
        group_node = aliased(Node)

        stmt = (
            select(TemplateField)
            .join(Node, TemplateField.node_id == Node.id)
            .join(group_node, Node.parent_id == group_node.id)
            .join(Template, group_node.parent_id == Template.node_id)
            .join(template_tree, Template.id == template_tree.c.template_id)
            .where(Node.node_type == NodeType.TEMPLATE_FIELD)
            .order_by(
                template_tree.c.depth,
                template_tree.c.inheritance_order,
                group_node.sort_order,
                Node.sort_order
            )
        )

        result = await self.db.scalars(stmt)
        return list(result.unique().all())

