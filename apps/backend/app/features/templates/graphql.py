import strawberry
from uuid import UUID
from strawberry.types import Info
from strawberry.scalars import JSON
from typing import TYPE_CHECKING

from app.core import ValidatedName
from app.core.field_types import StorageType

if TYPE_CHECKING:
    from app.graphql import Context

@strawberry.type(name="FieldType")
class FieldTypeType:
    """Represents a field type for Templates."""
    id: UUID
    name: str
    display_name: str
    description: str | None
    storage_type: StorageType

@strawberry.type(name="TemplateField")
class TemplateFieldType:
    """Represents a field within a Template."""
    id: UUID

    field_type: FieldTypeType

    name: str
    display_name: str | None
    description: str | None

    source: str | None
    default_value: JSON | None

    sort_order: int
    is_shared: bool
    is_unversioned: bool

    is_required: bool
    regex: str | None
    min_length: int | None
    max_length: int | None
    min_value: int | None
    max_value: int | None

@strawberry.type(name="Template")
class TemplateType:
    """Represents a Template with its fields."""
    id: UUID
    name: str
    display_name: str
    description: str | None

    @strawberry.field
    async def fields(self, info: Info["Context"]) -> list[TemplateFieldType]:
        """Returns the fields associated with this Template."""
        return await info.context.services.template_fields.get_by_template_id(self.id)

    @strawberry.field
    async def all_fields(self, info: Info["Context"]) -> list[TemplateFieldType]:
        """Returns all fields associated with this Template, including inherited fields."""
        return await info.context.services.templates.get_all_fields(self.id)

    @strawberry.field
    async def base_templates(self, info: Info["Context"]) -> list["TemplateType"]:
        """Returns the base templates associated with this Template."""
        return await info.context.services.templates.get_base_templates(self.id)

@strawberry.input
class TemplateFieldInput:
    """Input type for creating or updating a TemplateField."""
    template_id: UUID
    field_type_id: UUID

    name: ValidatedName
    display_name: str | None
    description: str | None = None

    source: str | None = None
    default_value: JSON | None = None

    sort_order: int = 0

    is_shared: bool = False
    is_unversioned: bool = False

    is_required: bool = False
    regex: str | None = None
    min_length: int | None = None
    max_length: int | None = None
    min_value: int | None = None
    max_value: int | None = None

@strawberry.input
class TemplateInput:
    """Input type for creating or updating a Template."""
    name: ValidatedName
    display_name: str | None
    description: str | None = None
    fields: list[TemplateFieldInput] = strawberry.field(default_factory=list)

@strawberry.input
class FieldTypeInput:
    """Input type for creating or updating a FieldType."""
    name: ValidatedName
    display_name: str | None
    description: str | None
    storage_type: StorageType
