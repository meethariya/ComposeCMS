from strawberry import UNSET

from .graphql import CreateFieldTypeInput, FieldTypeType
from .models import FieldType


def field_type_to_schema(field_type_model: FieldType) -> FieldTypeType:
    return FieldTypeType(
        id=field_type_model.id,
        name=field_type_model.name,
        description=field_type_model.description,
        display_name=field_type_model.display_name,
        storage_type=field_type_model.storage_type,
    )


def create_field_type_to_model(field_type_input: CreateFieldTypeInput) -> FieldType:
    return FieldType(
        name=field_type_input.name,
        description=field_type_input.description
        if field_type_input.description is not UNSET
        else None,
        display_name=field_type_input.display_name or field_type_input.name,
        storage_type=field_type_input.storage_type,
    )
