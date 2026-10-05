from typing import override
from uuid import UUID

from sqlalchemy.orm import selectinload
from strawberry import UNSET

from app.core.CopyableService import CopyableService, CopyContext
from app.core.exceptions import ConflictError, NotFoundError
from app.core.field_types.base import NodeType
from app.core.validators import validate_node_name
from app.features.layout.repository import LayoutRepository
from app.features.nodes.graphql import CreateNodeInput
from app.features.nodes.mapper import create_input_to_model, model_to_schema

from .graphql import (
    CreateTemplateFieldInput,
    TemplateDesignerInput,
    TemplateFieldGroupType,
    TemplateFieldType,
    TemplateType,
    UpdateTemplateFieldInput,
    UpdateTemplateInput,
)
from .mapper import (
    create_template_field_from_update_schema,
    template_field_to_schema,
    template_to_schema,
)
from .models import Template
from .repository import (
    TemplateFieldRepository,
    TemplateRepository,
)
from .util import TemplateUtil


class TemplateService(CopyableService):
    node_types = frozenset({NodeType.TEMPLATE})

    def __init__(
        self,
        repository: TemplateRepository,
        layout_repository: LayoutRepository,
        util: TemplateUtil,
    ):
        self.repository = repository
        self.layout_repository = layout_repository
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
            raise NotFoundError("Node not found", field="Node")
        node, has_children = node_model

        template = await self.repository.get_by_node_id(node.id)
        if not template:
            raise NotFoundError("Template not found", field="Template")

        return template_to_schema(template, has_children)

    async def get_by_id(self, template_id: UUID) -> TemplateType | None:
        template = await self.repository.get_by_id(template_id)

        if not template:
            return None

        return template_to_schema(template)

    async def get_base_templates(self, template_id: UUID) -> list[TemplateType]:
        template = await self.repository.get_by_id(
            template_id, selectinload(Template.base_templates)
        )

        if not template:
            return []

        return [template_to_schema(base_template) for base_template in template.base_templates]

    async def update(self, template_id: UUID, input: UpdateTemplateInput) -> TemplateType | None:
        template = await self.repository.get_by_id(
            template_id, selectinload(Template.base_templates)
        )

        if not template:
            return None

        has_children: bool | None = None
        if input.node is not UNSET and input.node is not None:
            updated_node, has_children = await self.util.node_util.update_node(
                template.node, input.node, None
            )
            template.node = updated_node

        if input.base_templates is not UNSET:
            requested_base_template_ids = list(
                dict.fromkeys(
                    base_template_id
                    for base_template_id in (input.base_templates or [])
                    if base_template_id != template_id
                )
            )

            if not requested_base_template_ids:
                await self.repository.replace_base_templates(template_id, [])
            else:
                base_templates = await self.repository.get_by_ids(requested_base_template_ids)
                if len(base_templates) == len(requested_base_template_ids):
                    templates_by_id = {
                        base_template.id: base_template for base_template in base_templates
                    }
                    resolved_base_template_ids = [
                        templates_by_id[base_template_id].id
                        for base_template_id in requested_base_template_ids
                    ]
                else:
                    base_templates = await self.repository.get_by_node_ids(
                        requested_base_template_ids
                    )
                    if len(base_templates) != len(requested_base_template_ids):
                        raise NotFoundError(
                            "Invalid base template ID provided.", field="Base template"
                        )
                    templates_by_node_id = {
                        base_template.node_id: base_template for base_template in base_templates
                    }
                    resolved_base_template_ids = [
                        templates_by_node_id[base_template_node_id].id
                        for base_template_node_id in requested_base_template_ids
                    ]

                if await self.repository.has_inheritance_cycle(
                    template.id, resolved_base_template_ids
                ):
                    raise ConflictError(
                        "Adding these base templates would create a circular inheritance."
                    )

                await self.repository.replace_base_templates(
                    template_id, resolved_base_template_ids
                )

        if input.layout_id is not UNSET:
            layout_id = input.layout_id
            if layout_id is None:
                template.layout_id = layout_id
            else:
                layout = await self.layout_repository.get_by_id(layout_id)
                if layout is None:
                    layout = await self.layout_repository.get_by_node_id(layout_id)
                    if layout is None:
                        raise NotFoundError("Layout not found", field="Layout")
                template.layout_id = layout.id

        updated_template = await self.repository.update(template)

        if has_children is None:
            has_children = await self.util.node_util.has_children(updated_template.node.id)

        await self.repository.db.commit()
        return template_to_schema(updated_template, has_children)

    async def template_designer(self, input: TemplateDesignerInput) -> TemplateType:
        """Update template's groups and fields"""

        # get template
        template = await self.repository.get_by_id(input.template_id)

        if not template:
            raise NotFoundError(
                f"Template with id: {input.template_id} not found", field="Template"
            )

        existing_groups = await self.util.node_util.get_children(template.node_id)
        remaining_group_ids = {g[0].id for g in existing_groups}

        for index, group in enumerate(input.groups):
            group_id = group.id
            if group_id is not None:
                # update group node
                node = await self.util.node_util.get_by_id(group_id)
                if not node:
                    raise NotFoundError(
                        f"Template field group with id: {group_id} not found",
                        field="Template field group",
                    )

                node = node[0]

                if node.parent_id != template.node_id:
                    raise ConflictError(f"Group id {group_id} belongs to a different template")

                if node.name != group.name:
                    node = await self.util.node_util._rename(node, group.name)
                    await self.util.node_util.node_repository.update(node)

                # removing the id from existing_groups
                remaining_group_ids.discard(group_id)
            else:
                # create group node
                validate_node_name(group.name)

                node = create_input_to_model(
                    CreateNodeInput(
                        name=group.name,
                        description=None,
                        node_type=NodeType.TEMPLATE_FIELD_GROUP,
                        display_name=group.name,
                        parent_id=template.node_id,
                        sort_order=index,
                    )
                )
                node = await self.util.node_util.create_node(node)

            # update/create fields
            input_fields = group.fields

            existing_fields = await self.util.node_util.get_children(node.id)
            remaining_field_ids = {f[0].id for f in existing_fields}

            for field_index, field in enumerate(input_fields):
                field_id = field.id
                if field_id is not None:
                    # update the field
                    field_model = await self.util.get_template_field_by_id(field_id)
                    if not field_model:
                        raise NotFoundError(
                            f"Template field with id: {field_id} not found", field="Template field"
                        )

                    field_node = field_model.node
                    if field_node.parent_id != node.id:
                        raise ConflictError(f"Field ID {field_id} belongs to a different group")

                    if field_node.name != field.name:
                        field_node = await self.util.node_util._rename(field_node, field.name)
                        await self.util.node_util.node_repository.update(field_node)

                    field_model.field_type_id = field.field_type_id
                    field_model.source = field.source
                    field_model.is_shared = field.is_shared
                    field_model.is_unversioned = field.is_unversioned

                    updated_field = await self.util.template_field_repository.update(field_model)

                    # removing the id from existing_fields
                    remaining_field_ids.discard(updated_field.node_id)
                else:
                    # create the field
                    create_field = create_template_field_from_update_schema(
                        field, node.id, field_index
                    )

                    await self.util.create_template_field_util(create_field)

            # removing all the remaining existing fields.
            existing_fields_to_delete = list(
                filter(lambda f: f[0].id in remaining_field_ids, existing_fields)
            )
            await self.util.node_util.delete_all(
                list(map(lambda n: n[0], existing_fields_to_delete))
            )

        # remove all the remaining existing groups cascading it's fields as well
        existing_groups_to_delete = list(
            filter(lambda g: g[0].id in remaining_group_ids, existing_groups)
        )
        await self.util.node_util.delete_all(list(map(lambda n: n[0], existing_groups_to_delete)))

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
        return [
            TemplateFieldGroupType(node=model_to_schema(group[0], group[1])) for group in groups
        ]

    async def get_effective_groups(self, template_id: UUID) -> list[TemplateFieldGroupType]:
        groups = await self.util.get_effective_groups(template_id)
        return [TemplateFieldGroupType(node=model_to_schema(group)) for group in groups]

    async def get_fields(self, node_id: UUID) -> list[TemplateFieldType]:
        field_node_ids = await self.util.node_util.get_children(node_id)
        fields = await self.util.template_field_repository.get_all_by_node_ids(
            [field[0].id for field in field_node_ids]
        )
        fields_by_node_id = {field.node_id: field for field in fields}
        ordered_fields = [
            fields_by_node_id[node.id] for node, _ in field_node_ids if node.id in fields_by_node_id
        ]
        return [template_field_to_schema(field, False) for field in ordered_fields]

    @override
    async def copy(self, context: CopyContext) -> None:
        """Copies template and its base templates to different node. Does not copy it's groups"""

        template = await self.util.get_template_by_node_id(
            context.original_node_id,
            selectinload(Template.base_templates),
        )

        template = template[0]

        # create new Item object
        new_template = self.util.node_util.clone_model_instance(
            template,
            set(
                [
                    "id",
                    "created_at",
                    "updated_at",
                    "node_id",
                ]
            ),
        )

        # update new node details
        new_template.node_id = context.new_node.id

        # save in DB to get UUID.
        new_template = await self.repository.create(new_template)

        # add new records for base templates
        base_template_ids = list(map(lambda b: b.id, template.base_templates))
        await self.repository.replace_base_templates(new_template.id, base_template_ids)


class TemplateFieldService(CopyableService):
    node_types = frozenset({NodeType.TEMPLATE_FIELD})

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
            raise NotFoundError("Node not found", field="Node")
        node, has_children = node_model

        template_field = await self.repository.get_by_node_id(node.id)
        if not template_field:
            raise NotFoundError("Template Field not found", field="Template Field")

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
            raise ConflictError("Can copy a template field inside template field group only.")

        template_field = await self.util.get_template_field_by_node_id(context.original_node_id)

        if not template_field:
            raise NotFoundError("Template field not found", field="Template field")

        template_field = template_field[0]

        # create new template field object
        new_template_field = self.util.node_util.clone_model_instance(
            template_field, set(["id", "created_at", "updated_at", "node_id"])
        )

        # update new node details
        new_template_field.node_id = context.new_node.id

        new_template_field = await self.repository.create(new_template_field)


class TemplateFieldGroupService(CopyableService):
    node_types = frozenset({NodeType.TEMPLATE_FIELD_GROUP})

    def __init__(self, repository: TemplateRepository, util: TemplateUtil):
        self.repository = repository
        self.util = util

    @override
    async def copy(self, context: CopyContext) -> None:
        """Copies template group to different node. Does not copy it's fields"""

        # ensure the parent is a template only.
        parent_node = await self.util.node_util.get_by_id(context.parent_node_id)
        if not parent_node or parent_node[0].node_type != NodeType.TEMPLATE:
            raise ConflictError("Can copy a template field group inside template only.")
