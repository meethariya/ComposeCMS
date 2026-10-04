import re
from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy.sql.base import ExecutableOption
from strawberry import UNSET

from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.core.field_types.base import NodeType, ValidationConfig
from app.core.validators import validate_field_value
from app.features.nodes.util import NodeUtil

from .graphql import CreateTemplateFieldInput, UpdateTemplateFieldInput
from .mapper import create_template_field_to_model
from .models import Template, TemplateField
from .repository import TemplateFieldRepository, TemplateRepository

if TYPE_CHECKING:
    from app.features.field_types.repository import FieldTypeRepository
    from app.features.layout.models import Layout
    from app.features.nodes.models import Node


class TemplateUtil:
    def __init__(
        self,
        template_repository: TemplateRepository,
        template_field_repository: TemplateFieldRepository,
        field_type_repository: FieldTypeRepository,
        node_util: NodeUtil,
    ) -> None:
        self.template_repository = template_repository
        self.template_field_repository = template_field_repository
        self.field_type_repository = field_type_repository
        self.node_util = node_util

    async def validated_default_value(self, template_field: TemplateField, value: Any):
        field_type = await self.field_type_repository.get_by_id(template_field.field_type_id)
        if not field_type:
            raise NotFoundError("Invalid field type", field="Field type")

        config = ValidationConfig(
            required=template_field.is_required,
            min_length=template_field.min_length,
            max_length=template_field.max_length,
            min_value=template_field.min_value,
            max_value=template_field.max_value,
            regex=template_field.regex,
        )
        field_value = validate_field_value(field_type.name, value, field_type.storage_type, config)
        return field_value

    def validate_regex(self, regex_value: str | None) -> None:
        # Validate provided regex to ensure it's a valid pattern before persisting
        if not regex_value:
            return

        try:
            re.compile(regex_value)
        except re.error as e:
            raise ValidationError(f"Invalid regex provided: {e}") from e

    async def get_template_by_node_id(
        self, node_id: UUID, *options: ExecutableOption
    ) -> tuple[Template, bool]:
        """Gets an template by node id."""
        node_model = await self.node_util.get_by_id(node_id)
        if not node_model:
            raise NotFoundError("Node not found", field="Node")
        node, has_children = node_model

        item = await self.template_repository.get_by_node_id(node.id, *options)
        if not item:
            raise NotFoundError("Template not found", field="Template")

        return (item, has_children)

    async def get_template_field_by_node_id(
        self, node_id: UUID, *options: ExecutableOption
    ) -> tuple[TemplateField, bool] | None:
        """Gets an template field by node id."""
        node_model = await self.node_util.get_by_id(node_id)
        if not node_model:
            raise NotFoundError("Node not found", field="Node")
        node, has_children = node_model

        template_field = await self.template_field_repository.get_by_node_id(node.id, *options)
        if not template_field:
            raise NotFoundError("Template Field not found", field="Template Field")

        return (template_field, has_children)

    async def create_template_field_util(self, input: CreateTemplateFieldInput) -> TemplateField:
        self.validate_regex(input.regex)

        template_field = create_template_field_to_model(input)

        # validate default value
        template_field.default_value = await self.validated_default_value(
            template_field, template_field.default_value
        )

        # create the node
        node = await self.node_util.create_node(template_field.node)
        node.node_type = NodeType.TEMPLATE_FIELD
        template_field.node = node

        saved_template_field = await self.template_field_repository.create(template_field)
        return saved_template_field

    async def update_template_field_util(
        self, input: UpdateTemplateFieldInput, parent_node_id: UUID | None = None
    ) -> TemplateField:
        if not input.id:
            raise ValidationError("ID is required to update the template field")

        template_field = await self.template_field_repository.get_by_id(input.id)
        if not template_field:
            raise NotFoundError("Template field not found", field="Template field")

        if parent_node_id is not None and template_field.node.parent_id != parent_node_id:
            raise ConflictError(
                f"Template field with id {template_field.id} belongs to a different group"
            )

        if (
            input.field_type_id is not UNSET
            and input.field_type_id is not None
            and template_field.field_type_id != input.field_type_id
        ):
            field_type = await self.field_type_repository.get_by_id(input.field_type_id)
            if not field_type:
                raise NotFoundError("Invalid field type", field="Field type")

            template_field.field_type_id = input.field_type_id

        if input.node:
            node = await self.node_util.update_node(template_field.node, input.node)
            template_field.node = node[0]

        if input.source is not UNSET:
            template_field.source = input.source

        if input.is_shared is not UNSET and input.is_shared is not None:
            template_field.is_shared = input.is_shared
        if input.is_unversioned is not UNSET and input.is_unversioned is not None:
            template_field.is_unversioned = input.is_unversioned
        if input.is_required is not UNSET and input.is_required is not None:
            template_field.is_required = input.is_required

        if input.regex is not UNSET:
            self.validate_regex(input.regex)
            template_field.regex = input.regex

        if input.min_length is not UNSET:
            template_field.min_length = input.min_length
        if input.max_length is not UNSET:
            template_field.max_length = input.max_length
        if input.min_value is not UNSET:
            template_field.min_value = input.min_value
        if input.max_value is not UNSET:
            template_field.max_value = input.max_value

        # Validate the new default, or ensure the existing value still meets
        # the updated rules.
        if input.default_value is not UNSET and template_field.default_value != input.default_value:
            template_field.default_value = await self.validated_default_value(
                template_field, input.default_value
            )
        else:
            await self.validated_default_value(template_field, template_field.default_value)

        return await self.template_field_repository.update(template_field)

    async def get_effective_groups(self, template_id: UUID) -> list[Node]:
        return await self.template_repository.get_effective_groups(template_id)

    async def get_effective_fields(self, template_id: UUID) -> list[TemplateField]:
        return await self.template_field_repository.get_effective_fields(template_id)

    async def get_effective_layout(self, template_id: UUID) -> Layout | None:
        return await self.template_repository.get_effective_layout(template_id)

    async def get_template_by_id(self, template_id: UUID) -> Template | None:
        return await self.template_repository.get_by_id(template_id)

    async def get_template_field_by_id(self, template_field_id: UUID) -> TemplateField | None:
        return await self.template_field_repository.get_by_id(template_field_id)


class TemplateHierarchyUtil:
    @staticmethod
    def get_template_node(node: Node) -> Node | None:
        if node.node_type == NodeType.TEMPLATE:
            return node

        if node.node_type == NodeType.TEMPLATE_FIELD_GROUP:
            return node.parent

        if node.node_type == NodeType.TEMPLATE_FIELD:
            group = TemplateHierarchyUtil.get_group_node(node)
            if group:
                return TemplateHierarchyUtil.get_template_node(group)

        return None

    @staticmethod
    def get_group_node(node: Node) -> Node | None:
        if node.node_type == NodeType.TEMPLATE_FIELD_GROUP:
            return node

        if node.node_type == NodeType.TEMPLATE_FIELD:
            return node.parent

        return None

    @staticmethod
    def get_group_nodes(node: Node) -> list[Node]:
        if node.node_type == NodeType.TEMPLATE:
            return node.children

        return []

    @staticmethod
    def get_field_nodes(node: Node) -> list[Node]:
        if node.node_type == NodeType.TEMPLATE:
            return [
                field
                for group in TemplateHierarchyUtil.get_group_nodes(node)
                for field in TemplateHierarchyUtil.get_field_nodes(group)
            ]

        if node.node_type == NodeType.TEMPLATE_FIELD_GROUP:
            return node.children

        return []
