import re
from uuid import UUID
from typing import Any
from strawberry import UNSET
from sqlalchemy.sql.base import ExecutableOption

from app.core.field_types.base import ValidationConfig
from app.core.validators import validate_field_value
from app.features.nodes.util import NodeUtil

from .graphql import UpdateTemplateFieldInput
from .models import Template, TemplateField
from .repository import TemplateRepository, TemplateFieldRepository, FieldTypeRepository

class TemplateUtil:
    def __init__(
            self,
            template_repository: TemplateRepository,
            template_field_repository: TemplateFieldRepository,
            field_type_repository: FieldTypeRepository,
            node_util: NodeUtil
        ) -> None:
        self.template_repository = template_repository
        self.template_field_repository = template_field_repository
        self.field_type_repository = field_type_repository
        self.node_util = node_util

    async def validated_default_value(self, template_field: TemplateField, value: Any):
        field_type = await self.field_type_repository.get_by_id(template_field.field_type_id)
        if not field_type:
            raise ValueError("Invalid field type")

        config = ValidationConfig(
            required=template_field.is_required,
            min_length=template_field.min_length,
            max_length=template_field.max_length,
            min_value=template_field.min_value,
            max_value=template_field.max_value,
            regex=template_field.regex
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
            raise ValueError(f"Invalid regex provided: {e}")

    async def get_template_by_node_id(self, node_id: UUID, *options: ExecutableOption) -> tuple[Template, bool]:
        """Gets an template by node id."""
        node_model = await self.node_util.get_by_id(node_id)
        if not node_model:
            raise ValueError("Node not found")
        node, has_children = node_model

        item = await self.template_repository.get_by_node_id(node.id, *options)
        if not item:
            raise ValueError("Template not found")

        return (item, has_children)

    async def get_template_field_by_node_id(self, node_id: UUID, *options: ExecutableOption) -> tuple[TemplateField, bool] | None:
        """Gets an template field by node id."""
        node_model = await self.node_util.get_by_id(node_id)
        if not node_model:
            raise ValueError("Node not found")
        node, has_children = node_model

        template_field = await self.template_field_repository.get_by_node_id(node.id, *options)
        if not template_field:
            raise ValueError("Template Field not found")

        return (template_field, has_children)

    async def update_template_field_util(self, input: UpdateTemplateFieldInput) -> TemplateField:

        template_field = await self.template_field_repository.get_by_id(input.id)
        if not template_field:
            raise ValueError("Template field not found")

        if input.field_type_id is not UNSET and input.field_type_id is not None and template_field.field_type_id!=input.field_type_id:
            field_type = await self.field_type_repository.get_by_id(input.field_type_id)
            if not field_type:
                raise ValueError("Invalid field type")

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

        # validate new default value, else validate existing one incase new rules don't allow default value
        if input.default_value is not UNSET and template_field.default_value!=input.default_value:
            template_field.default_value = await self.validated_default_value(template_field, input.default_value)
        else:
            await self.validated_default_value(template_field, template_field.default_value)

        return await self.template_field_repository.update(template_field)
