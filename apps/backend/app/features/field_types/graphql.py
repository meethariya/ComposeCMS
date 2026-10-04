from uuid import UUID

import strawberry

from app.core.customschema import ValidatedName
from app.core.field_types.base import StorageType


@strawberry.type(name="FieldType")
class FieldTypeType:
    """Represents a field type for Templates."""

    id: UUID
    name: str
    display_name: str
    description: str | None
    storage_type: StorageType


@strawberry.input
class CreateFieldTypeInput:
    """Input type for creating a FieldType."""

    name: ValidatedName
    display_name: str | None = strawberry.UNSET
    description: str | None = strawberry.UNSET
    storage_type: StorageType


@strawberry.input
class UpdateFieldTypeInput:
    """Input type for updating a FieldType."""

    name: ValidatedName | None = strawberry.UNSET
    display_name: str | None = strawberry.UNSET
    description: str | None = strawberry.UNSET
    storage_type: StorageType | None = strawberry.UNSET
