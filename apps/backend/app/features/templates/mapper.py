from .graphql import (
    FieldTypeInput,
    FieldTypeType,
    TemplateFieldInput,
    TemplateFieldType,
    TemplateInput,
    TemplateType,
)
from .models import FieldType, Template, TemplateField


def field_type_to_schema(field_type_model: FieldType) -> FieldTypeType:
    return FieldTypeType(
        id=field_type_model.id,
        name=field_type_model.name,
        description=field_type_model.description,
        display_name=field_type_model.display_name,
        storage_type=field_type_model.storage_type,
    )


def field_type_to_model(field_type_input: FieldTypeInput) -> FieldType:
    return FieldType(
        name=field_type_input.name,
        description=field_type_input.description,
        display_name=field_type_input.display_name or field_type_input.name,
        storage_type=field_type_input.storage_type,
    )


def template_field_to_schema(template_field_model: TemplateField) -> TemplateFieldType:

    return TemplateFieldType(
        id=template_field_model.id,
        field_type=field_type_to_schema(template_field_model.field_type),
        name=template_field_model.name,
        display_name=template_field_model.display_name,
        description=template_field_model.description,
        source=template_field_model.source,
        default_value=template_field_model.default_value,
        sort_order=template_field_model.sort_order,
        is_required=template_field_model.is_required,
        is_shared=template_field_model.is_shared,
        is_unversioned=template_field_model.is_unversioned,
        regex=template_field_model.regex,
        max_length=template_field_model.max_length,
        min_length=template_field_model.min_length,
        max_value=template_field_model.max_value,
        min_value=template_field_model.min_value
    )


def template_field_to_model(
    template_field_input: TemplateFieldInput,
    template_model: Template | None = None,
) -> TemplateField:
    template_field = TemplateField(
        name=template_field_input.name,
        display_name=template_field_input.display_name if template_field_input.display_name else template_field_input.name,
        description=template_field_input.description,
        source=template_field_input.source,
        default_value=template_field_input.default_value,
        sort_order=template_field_input.sort_order,
        is_shared=template_field_input.is_shared,
        is_unversioned=template_field_input.is_unversioned,
        field_type_id=template_field_input.field_type_id,
        template_id=template_field_input.template_id,
        is_required=template_field_input.is_required,
        regex=template_field_input.regex,
        max_length=template_field_input.max_length,
        min_length=template_field_input.min_length,
        max_value=template_field_input.max_value,
        min_value=template_field_input.min_value
    )
    template_field.field_type_id = template_field_input.field_type_id

    if template_model is not None:
        template_field.template = template_model

    return template_field


def template_to_schema(template_model: Template) -> TemplateType:
    return TemplateType(
        id=template_model.id,
        name=template_model.name,
        display_name=template_model.display_name if template_model.display_name else template_model.name,
        description=template_model.description,
    )


def template_to_model(template_input: TemplateInput) -> Template:
    template_model = Template(
        name=str(template_input.name),
        display_name=template_input.display_name if template_input.display_name else template_input.name,
        description=template_input.description,
    )

    template_model.fields = [
        template_field_to_model(field_input, template_model)
        for field_input in template_input.fields or []
    ]

    return template_model
