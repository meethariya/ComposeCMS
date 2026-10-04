from uuid import UUID

from strawberry import UNSET

from app.core.exceptions import ValidationError
from app.core.field_types.base import NodeType
from app.core.validators import validate_node_name
from app.features.field_types.mapper import field_type_to_schema
from app.features.nodes.graphql import CreateNodeInput
from app.features.nodes.mapper import create_input_to_model, model_to_schema

from .graphql import (
    CreateTemplateFieldInput,
    TemplateDesignerFieldInput,
    TemplateFieldType,
    TemplateType,
)
from .models import Template, TemplateField


def template_field_to_schema(
    template_field_model: TemplateField, has_children: bool = False
) -> TemplateFieldType:

    return TemplateFieldType(
        id=template_field_model.id,
        field_type=field_type_to_schema(template_field_model.field_type),
        node=model_to_schema(template_field_model.node, has_children),
        source=template_field_model.source,
        default_value=template_field_model.default_value,
        is_required=template_field_model.is_required,
        is_shared=template_field_model.is_shared,
        is_unversioned=template_field_model.is_unversioned,
        regex=template_field_model.regex,
        max_length=template_field_model.max_length,
        min_length=template_field_model.min_length,
        max_value=template_field_model.max_value,
        min_value=template_field_model.min_value,
        created_at=template_field_model.created_at,
        updated_at=template_field_model.updated_at,
    )


def create_template_field_to_model(input: CreateTemplateFieldInput) -> TemplateField:
    template_field = TemplateField(
        field_type_id=input.field_type_id,
        node=create_input_to_model(input.node),
        source=input.source if input.source is not UNSET else None,
        default_value=input.default_value if input.default_value is not UNSET else None,
        is_shared=input.is_shared if input.is_shared is not UNSET else None,
        is_unversioned=input.is_unversioned if input.is_unversioned is not UNSET else None,
        is_required=input.is_required if input.is_required is not UNSET else None,
        regex=input.regex if input.regex is not UNSET else None,
        max_length=input.max_length if input.max_length is not UNSET else None,
        min_length=input.min_length if input.min_length is not UNSET else None,
        max_value=input.max_value if input.max_value is not UNSET else None,
        min_value=input.min_value if input.min_value is not UNSET else None,
    )

    return template_field


def create_template_field_from_update_schema(
    field: TemplateDesignerFieldInput, parent_node_id: UUID, default_sort_order: int
) -> CreateTemplateFieldInput:
    if not field.field_type_id:
        raise ValidationError("Field Type is required to create a template field")
    if not field.name:
        raise ValidationError("Field name is required to create a template field")

    validate_node_name(field.name)

    create_field = CreateTemplateFieldInput(
        node=CreateNodeInput(
            name=field.name,
            description=None,
            display_name=field.name,
            node_type=NodeType.TEMPLATE_FIELD,
            parent_id=parent_node_id,
            sort_order=default_sort_order,
        ),
        field_type_id=field.field_type_id,
        default_value=None,
        is_required=None,
        is_shared=field.is_shared,
        is_unversioned=field.is_unversioned,
        max_length=None,
        min_length=None,
        max_value=None,
        min_value=None,
        regex=None,
        source=field.source,
    )

    return create_field


def template_to_schema(template_model: Template, has_children: bool = False) -> TemplateType:
    return TemplateType(
        id=template_model.id,
        node=model_to_schema(template_model.node, has_children),
        created_at=template_model.created_at,
        updated_at=template_model.updated_at,
        layout_id=template_model.layout_id,
    )
