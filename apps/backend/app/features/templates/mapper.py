from uuid import UUID

from strawberry import UNSET

from app.features.nodes.mapper import model_to_schema, create_input_to_model
from app.features.field_types.mapper import field_type_to_schema
from app.features.nodes.graphql import CreateNodeInput
from app.core.field_types.base import NodeType

from .graphql import (
    CreateTemplateFieldInput,
    TemplateFieldType,
    TemplateType,
    UpdateTemplateFieldInput
)
from .models import Template, TemplateField

def template_field_to_schema(template_field_model: TemplateField, has_children: bool = False) -> TemplateFieldType:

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
        min_value=template_field_model.min_value
    )

def create_template_field_to_model(input: CreateTemplateFieldInput) -> TemplateField:
    template_field = TemplateField(
        field_type_id=input.field_type_id,
        node = create_input_to_model(input.node),
        source=input.source if input.source is not UNSET else None,
        default_value=input.default_value if input.default_value is not UNSET else None,
        is_shared=input.is_shared if input.is_shared is not UNSET else None,
        is_unversioned=input.is_unversioned if input.is_unversioned is not UNSET else None,
        is_required=input.is_required if input.is_required is not UNSET else None,
        regex=input.regex if input.regex is not UNSET else None,
        max_length=input.max_length if input.max_length is not UNSET else None,
        min_length=input.min_length if input.min_length is not UNSET else None,
        max_value=input.max_value if input.max_value is not UNSET else None,
        min_value=input.min_value if input.min_value is not UNSET else None
    )

    return template_field

def create_template_field_from_update_schema(field: UpdateTemplateFieldInput, parent_node_id: UUID, default_sort_order: int) -> CreateTemplateFieldInput:
    if not field.field_type_id:
        raise ValueError("Field Type is required to create a template field")
    if not field.node or not field.node.name:
        raise ValueError("Field name is required to create a template field")

    create_field = CreateTemplateFieldInput(
        node=CreateNodeInput(
            name=field.node.name,
            description=field.node.description if field.node.description is not UNSET else None,
            display_name=field.node.display_name or field.node.name,
            node_type=NodeType.TEMPLATE_FIELD,
            parent_id=parent_node_id,
            sort_order=field.node.sort_order if field.node.sort_order is not UNSET and field.node.sort_order is not None else default_sort_order,
        ),
        field_type_id=field.field_type_id,
        default_value= field.default_value if field.default_value is not UNSET else None,
        is_required=field.is_required if field.is_required is not UNSET else None,
        is_shared=field.is_shared if field.is_shared is not UNSET else None,
        is_unversioned=field.is_unversioned if field.is_unversioned is not UNSET else None,
        max_length=field.max_length if field.max_length is not UNSET else None,
        min_length=field.min_length if field.min_length is not UNSET else None,
        max_value=field.max_value if field.max_value is not UNSET else None,
        min_value=field.min_value if field.min_value is not UNSET else None,
        regex=field.regex if field.regex is not UNSET else None,
        source=field.source if field.source is not UNSET else None,
    )

    return create_field

def template_to_schema(template_model: Template, has_children: bool = False) -> TemplateType:
    return TemplateType(
        id=template_model.id,
        node=model_to_schema(template_model.node, has_children),
        created_at=template_model.created_at,
        updated_at=template_model.updated_at,
    )
