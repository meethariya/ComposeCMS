from strawberry import UNSET

from app.features.nodes.mapper import model_to_schema, create_input_to_model
from app.features.field_types.mapper import field_type_to_schema

from .graphql import (
    CreateTemplateFieldInput,
    TemplateFieldType,
    TemplateType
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


def template_to_schema(template_model: Template, has_children: bool = False) -> TemplateType:
    return TemplateType(
        id=template_model.id,
        node=model_to_schema(template_model.node, has_children)
    )
