from uuid import UUID
from typing import TYPE_CHECKING, override
from sqlalchemy.orm import selectinload
from strawberry import UNSET

from app.core import validate_node_name
from app.core.CopyableService import CopyableService, CopyContext
from app.features.nodes.mapper import create_input_to_model

from .graphql import (
    CreateFieldTypeInput,
    UpdateFieldTypeInput,
    FieldTypeType,
    CreateTemplateFieldInput,
    UpdateTemplateFieldInput,
    TemplateFieldType,
    CreateTemplateInput,
    UpdateTemplateInput,
    TemplateType,
)
from .mapper import (
    create_field_type_to_model,
    field_type_to_schema,
    create_template_field_to_model,
    template_field_to_schema,
    template_to_schema,
)
from .repository import (
    FieldTypeRepository,
    TemplateFieldRepository,
    TemplateRepository,
)
from .util import TemplateUtil
from .models import Template

if TYPE_CHECKING:
    from app.features.nodes import Node

class TemplateService(CopyableService):

    def __init__(self, repository: TemplateRepository, util:TemplateUtil):
        self.repository = repository
        self.util = util

    async def create(self, input: CreateTemplateInput) -> TemplateType:

        # create the node
        node_model = create_input_to_model(input.node)
        node = await self.util.node_util.create_node(node_model)

        template = Template(node=node)

        saved_template = await self.repository.create(template)

        await self.repository.db.commit()
        # to avoid returning fields when creating a template, we set the fields to an empty list
        await self.repository.db.refresh(saved_template, ["fields"])

        return template_to_schema(saved_template)

    async def get_by_node_id(self, node_id: UUID) -> TemplateType | None:
        template = await self.util.get_template_by_node_id(node_id)

        return template_to_schema(template[0], template[1])

    async def get_by_path(self, path: str) -> TemplateType | None:
        """Gets an template by path."""
        node_model = await self.util.node_util.get_by_path(path)
        if not node_model:
            raise ValueError("Node not found")
        node, has_children = node_model

        template = await self.repository.get_by_node_id(node.id)
        if not template:
            raise ValueError("Template not found")

        return template_to_schema(template, has_children)

    async def get_by_id(self, template_id: UUID) -> TemplateType | None:
        template = await self.repository.get_by_id(
            template_id,
            selectinload(Template.fields),
            selectinload(Template.base_templates)
        )

        if not template:
            return None

        return template_to_schema(template)

    async def get_base_templates(self, template_id: UUID) -> list[TemplateType]:
        template = await self.repository.get_by_id(
            template_id,
            selectinload(Template.base_templates)
        )

        if not template:
            return []

        return [template_to_schema(base_template) for base_template in template.base_templates]

    async def get_all(self) -> list[TemplateType]:
        templates = await self.repository.get_all(
            selectinload(Template.fields),
            selectinload(Template.base_templates)
        )
        return [template_to_schema(template) for template in templates]

    async def get_all_fields(self, template_id: UUID) -> list[TemplateFieldType]:
        fields = await self.repository.get_all_inherited_fields(template_id)
        return [template_field_to_schema(field) for field in fields]

    async def update(self, template_id: UUID, input: UpdateTemplateInput) -> TemplateType | None:
        template = await self.repository.get_by_id(template_id)

        if not template:
            return None

        has_children: bool | None = None
        if input.node:
            updated_node, has_children = await self.util.node_util.update_node(template.node, input.node, None)
            template.node = updated_node

        if input.fields and len(input.fields) > 0:
            for field in input.fields:
                await self.util.update_template_field_util(field)

        updated_template = await self.repository.update(template)

        if has_children is None:
            has_children = await self.util.node_util.has_children(updated_template.node.id)

        await self.repository.db.commit()
        return template_to_schema(updated_template, has_children)

    async def delete(self, template_id: UUID) -> bool:
        template = await self.repository.get_by_id(template_id)

        if not template:
            return False

        await self.util.node_util.delete(template.node)
        await self.repository.db.commit()
        return True

    async def add_base_template(self, template_id: UUID, base_template_ids: list[UUID]) -> bool:
        template = await self.repository.get_by_id(template_id, selectinload(Template.base_templates))

        if not template:
            return False

        base_template_ids = list(dict.fromkeys(base_template_ids))

        # Prevent self-reference
        if template_id in base_template_ids:
            base_template_ids.remove(template_id)

        if not base_template_ids:
            return False

        base_templates = await self.repository.get_by_ids(base_template_ids)

        if not base_templates or len(base_templates) != len(base_template_ids):
            return False

        existing_base_template_ids = set(map(lambda bt: bt.id, template.base_templates))

        # Ignore relationships that already exist
        base_template_ids = [
            base_template_id
            for base_template_id in base_template_ids
            if base_template_id not in existing_base_template_ids
        ]

        if not base_template_ids:
            return False

        # check for cyclic inheritance using Postgres CTE
        if await self.repository.has_inheritance_cycle(template.id, base_template_ids):
            raise ValueError("Adding these base templates would create a circular inheritance.")

        # add new records for base templates
        await self.repository.add_base_templates(template.id, base_template_ids)

        await self.repository.db.commit()
        return True

    async def remove_base_template(self, template_id: UUID, base_template_ids: list[UUID]) -> bool:
        await self.repository.remove_base_templates(template_id, base_template_ids)
        await self.repository.db.commit()
        return True

    @override
    async def copy(self, context: CopyContext) -> None:
        """Copies template and its base templates to different node. Does not copy it's fields"""

        template = await self.util.get_template_by_node_id(
            context.original_node_id,
            selectinload(Template.base_templates),
        )

        template = template[0]

        # create new Item object
        new_template = self.util.node_util.clone_model_instance(template, set([
            "id",
            "created_at",
            "updated_at",
            "node_id",
            "fields"
            ])
        )

        # update new node details
        new_template.node_id = context.new_node.id
        new_template.fields = []

        # save in DB to get UUID.
        new_template = await self.repository.create(new_template)

        # add new records for base templates
        base_template_ids = list(map(lambda b: b.id, template.base_templates))
        await self.repository.add_base_templates(new_template.id, base_template_ids)


class TemplateFieldService(CopyableService):

    def __init__(self, repository: TemplateFieldRepository, util: TemplateUtil):
        self.repository = repository
        self.util = util

    async def create(self, input: CreateTemplateFieldInput) -> TemplateFieldType:
        self.util.validate_regex(input.regex)

        template_field = create_template_field_to_model(input)

        # validate default value
        template_field.default_value = await self.util.validated_default_value(template_field, template_field.default_value)

        # create the node
        node = await self.util.node_util.create_node(template_field.node)
        template_field.node = node

        saved_template_field = await self.repository.create(template_field)
        await self.repository.db.commit()

        return template_field_to_schema(saved_template_field)

    async def get_by_id(self, template_field_id: UUID) -> TemplateFieldType | None:
        template_field = await self.repository.get_by_id(template_field_id)

        if not template_field:
            return None

        return template_field_to_schema(template_field)

    async def get_by_node_id(self, node_id: UUID) -> TemplateFieldType | None:
        """Gets an template field by its node id."""
        template_field = await self.util.get_template_field_by_node_id(node_id)

        if not template_field:
            return None

        return template_field_to_schema(template_field[0], template_field[1])

    async def get_by_path(self, path: str) -> TemplateFieldType | None:
        """Gets an template field by path."""
        node_model = await self.util.node_util.get_by_path(path)
        if not node_model:
            raise ValueError("Node not found")
        node, has_children = node_model

        template_field = await self.repository.get_by_node_id(node.id)
        if not template_field:
            raise ValueError("Template Field not found")

        return template_field_to_schema(template_field, has_children)

    async def get_all(self) -> list[TemplateFieldType]:
        template_fields = await self.repository.get_all()
        return [template_field_to_schema(template_field) for template_field in template_fields]

    async def get_by_template_id(self, template_id: UUID) -> list[TemplateFieldType]:
        template_fields = await self.repository.get_by_template_id(template_id)
        return [template_field_to_schema(template_field) for template_field in template_fields]

    async def update(self, input: UpdateTemplateFieldInput) -> TemplateFieldType | None:
        updated_template_field = await self.util.update_template_field_util(input)

        await self.repository.db.commit()
        return template_field_to_schema(updated_template_field)

    async def delete(self, template_field_id: UUID) -> bool:
        template_field = await self.repository.get_by_id(template_field_id)

        if not template_field:
            return False

        await self.util.node_util.delete(template_field.node)
        await self.repository.db.commit()
        return True

    @override
    async def copy(self, context: CopyContext) -> None:
        """Copies template field to different node."""

        template_field = await self.util.get_template_field_by_node_id(context.original_node_id)

        if not template_field:
            raise ValueError("Template field not found")

        template_field = template_field[0]

        # create new template field object
        new_template_field = self.util.node_util.clone_model_instance(template_field, set([
            "id",
            "created_at",
            "updated_at",
            "template_id",
            "node_id"
            ])
        )

        # get template
        template = await self.util.get_template_by_node_id(context.parent_node_id)

        # update new node details
        new_template_field.node_id = context.new_node.id
        new_template_field.template_id = template[0].id

        new_template_field = await self.repository.create(new_template_field)


class FieldTypeService:

    def __init__(self, repository: FieldTypeRepository):
        self.repository = repository

    async def create(self, input: CreateFieldTypeInput) -> FieldTypeType:

        field_type = create_field_type_to_model(input)
        saved_field_type = await self.repository.create(field_type)
        await self.repository.db.commit()
        return field_type_to_schema(saved_field_type)

    async def get_by_id(self, field_type_id: UUID) -> FieldTypeType | None:
        field_type = await self.repository.get_by_id(field_type_id)

        if not field_type:
            return None

        return field_type_to_schema(field_type)

    async def get_all(self) -> list[FieldTypeType]:
        field_types = await self.repository.get_all()
        return [field_type_to_schema(field_type) for field_type in field_types]

    async def update(self, field_type_id: UUID, input: UpdateFieldTypeInput) -> FieldTypeType | None:
        field_type = await self.repository.get_by_id(field_type_id)

        if not field_type:
            return None

        if input.name is not UNSET and input.name is not None:
            field_type.name = validate_node_name(input.name)

        if input.display_name is not UNSET:
            field_type.display_name = input.display_name or field_type.name

        if input.description is not UNSET:
            field_type.description = input.description

        if input.storage_type is not UNSET and input.storage_type is not None:
            field_type.storage_type = input.storage_type

        updated_field_type = await self.repository.update(field_type)
        await self.repository.db.commit()
        return field_type_to_schema(updated_field_type)

    async def delete(self, field_type_id: UUID) -> bool:
        field_type = await self.repository.get_by_id(field_type_id)

        if not field_type:
            return False

        await self.repository.delete(field_type)
        await self.repository.db.commit()
        return True
