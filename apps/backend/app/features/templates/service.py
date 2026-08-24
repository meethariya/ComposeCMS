from uuid import UUID
from typing import override
from sqlalchemy.orm import selectinload
from strawberry import UNSET

from app.core.CopyableService import CopyableService, CopyContext
from app.core.field_types.base import NodeType
from app.features.nodes.mapper import create_input_to_model, model_to_schema
from app.features.nodes.graphql import CreateNodeInput

from .graphql import (
    CreateTemplateFieldInput,
    TemplateFieldGroupType,
    UpdateTemplateDesignerInput,
    UpdateTemplateFieldInput,
    TemplateFieldType,
    UpdateTemplateInput,
    TemplateType,
)
from .mapper import (
    create_template_field_from_update_schema,
    template_field_to_schema,
    template_to_schema,
)
from .repository import (
    TemplateFieldRepository,
    TemplateRepository,
)
from .util import TemplateUtil
from .models import Template

class TemplateService(CopyableService):

    def __init__(self, repository: TemplateRepository, util:TemplateUtil):
        self.repository = repository
        self.util = util

    async def create(self, input: CreateNodeInput) -> TemplateType:

        # create the node
        node_model = create_input_to_model(input)
        node_model.node_type = NodeType.TEMPLATE
        node = await self.util.node_util.create_node(node_model)

        template = Template(node=node)

        saved_template = await self.repository.create(template)

        await self.repository.db.commit()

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
        template = await self.repository.get_by_id(template_id)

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

    async def update(self, template_id: UUID, input: UpdateTemplateInput) -> TemplateType | None:
        template = await self.repository.get_by_id(template_id, selectinload(Template.base_templates))

        if not template:
            return None

        has_children: bool | None = None
        if input.node is not UNSET and input.node is not None:
            updated_node, has_children = await self.util.node_util.update_node(template.node, input.node, None)
            template.node = updated_node

        if input.base_templates is not UNSET and input.base_templates is not None:

            # Prevent self-reference
            base_template_ids = [id for id in input.base_templates if id != template_id]

            # deduplication
            base_template_ids = list(dict.fromkeys(base_template_ids))

            # check for invalid template IDs
            new_base_templates = await self.repository.get_by_ids(base_template_ids)
            if len(new_base_templates) != len(base_template_ids):
                raise ValueError("Invalid base template ID provided.")

            # check for cyclic inheritance using Postgres CTE
            if await self.repository.has_inheritance_cycle(template.id, base_template_ids):
                raise ValueError("Adding these base templates would create a circular inheritance.")

            await self.repository.replace_base_templates(template_id, base_template_ids)

        updated_template = await self.repository.update(template)

        if has_children is None:
            has_children = await self.util.node_util.has_children(updated_template.node.id)

        await self.repository.db.commit()
        return template_to_schema(updated_template, has_children)

    async def template_designer(self, input: UpdateTemplateDesignerInput) -> TemplateType:
        """Update template's groups and fields"""

        # get template
        template = await self.repository.get_by_id(input.template_id)

        if not template:
            raise ValueError(f"Template with id: {input.template_id} not found")

        existing_groups = await self.util.node_util.get_children(template.node_id)

        for index, group in enumerate(input.groups):
            if group.id is not UNSET and group.id is not None:
                # update group node
                node = await self.util.node_util.get_by_id(group.id)
                if not node:
                    raise ValueError(f"Template field group with id: {group.id} not found")

                if node[0].parent_id != template.node_id:
                    raise ValueError(f"Group id {group.id} belongs to a different template")

                node = (await self.util.node_util.update_node(node[0], group.node, node[1]))[0]

                # removing the id from existing_groups
                existing_groups = list(filter(lambda n: n[0].id != group.id ,existing_groups))
            else:
                #create group node
                if not group.node.name:
                    raise ValueError("Name is required to create a new group")
                node = create_input_to_model(CreateNodeInput(
                    name=group.node.name,
                    description=group.node.description if group.node.description is not UNSET else None,
                    node_type=NodeType.TEMPLATE_FIELD_GROUP,
                    display_name=group.node.display_name or group.node.name,
                    parent_id=template.node_id,
                    sort_order=group.node.sort_order if group.node.sort_order is not UNSET and group.node.sort_order is not None else index
                ))
                node = await self.util.node_util.create_node(node)

            # update/create fields
            input_fields = group.fields

            existing_fields = await self.util.node_util.get_children(node.id)
            for field_index, field in enumerate(input_fields or []):
                if field.id is not UNSET and field.id is not None:
                    # update the field
                    udpated_field = await self.util.update_template_field_util(field, node.id)

                    # removing the id from existing_fields
                    existing_fields = list(filter(lambda f: f[0].id != udpated_field.node_id, existing_fields))
                else:
                    # create the field
                    create_field = create_template_field_from_update_schema(field, node.id, field_index)

                    await self.util.create_template_field_util(create_field)

            # removing all the remaining existing fields.
            await self.util.node_util.delete_all(list(map(lambda f: f[0], existing_fields)))

        # remove all the remaining existing groups cascading it's fields as well
        await self.util.node_util.delete_all(list(map(lambda n: n[0], existing_groups)))

        await self.repository.db.commit()

        return template_to_schema(template, len(input.groups) > 0)

    async def delete(self, template_id: UUID) -> bool:
        template = await self.repository.get_by_id(template_id)

        if not template:
            return False

        await self.util.node_util.delete(template.node)
        await self.repository.db.commit()
        return True

    async def get_groups(self, node_id: UUID) -> list[TemplateFieldGroupType]:
        groups = await self.util.node_util.get_children(node_id)
        return [TemplateFieldGroupType(node=model_to_schema(group[0], group[1])) for group in groups]

    async def get_effective_groups(self, template_id: UUID) -> list[TemplateFieldGroupType]:
        groups = await self.util.get_effective_groups(template_id)
        return [TemplateFieldGroupType(node=model_to_schema(group)) for group in groups]

    async def get_fields(self, node_id: UUID) -> list[TemplateFieldType]:
        field_node_ids = await self.util.node_util.get_children(node_id)
        fields = await self.util.template_field_repository.get_all_by_node_ids([field[0].id for field in field_node_ids])
        return [template_field_to_schema(field, False) for field in fields]

    @override
    async def copy(self, context: CopyContext) -> None:
        """Copies template and its base templates to different node. Does not copy it's groups"""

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
            ])
        )

        # update new node details
        new_template.node_id = context.new_node.id

        # save in DB to get UUID.
        new_template = await self.repository.create(new_template)

        # add new records for base templates
        base_template_ids = list(map(lambda b: b.id, template.base_templates))
        await self.repository.replace_base_templates(new_template.id, base_template_ids)


class TemplateFieldService(CopyableService):

    def __init__(self, repository: TemplateFieldRepository, util: TemplateUtil):
        self.repository = repository
        self.util = util

    async def create(self, input: CreateTemplateFieldInput) -> TemplateFieldType:
        saved_template_field = await self.util.create_template_field_util(input)
        await self.repository.db.commit()

        return template_field_to_schema(saved_template_field)

    async def get_by_id(self, template_field_id: UUID) -> TemplateFieldType | None:
        template_field = await self.util.get_template_field_by_id(template_field_id)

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

        # ensure the parent is a group only.
        parent_node = await self.util.node_util.get_by_id(context.parent_node_id)
        if not parent_node or parent_node[0].node_type != NodeType.TEMPLATE_FIELD_GROUP:
            raise ValueError("Can copy a template field inside template field group only.")

        template_field = await self.util.get_template_field_by_node_id(context.original_node_id)

        if not template_field:
            raise ValueError("Template field not found")

        template_field = template_field[0]

        # create new template field object
        new_template_field = self.util.node_util.clone_model_instance(template_field, set([
            "id",
            "created_at",
            "updated_at",
            "node_id"
            ])
        )

        # update new node details
        new_template_field.node_id = context.new_node.id

        new_template_field = await self.repository.create(new_template_field)


class TemplateFieldGroupService(CopyableService):
    def __init__(self, repository: TemplateRepository, util:TemplateUtil):
        self.repository = repository
        self.util = util

    @override
    async def copy(self, context: CopyContext) -> None:
        """Copies template group to different node. Does not copy it's fields"""

        # ensure the parent is a template only.
        parent_node = await self.util.node_util.get_by_id(context.parent_node_id)
        if not parent_node or parent_node[0].node_type != NodeType.TEMPLATE:
            raise ValueError("Can copy a template field group inside template only.")

