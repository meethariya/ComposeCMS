import strawberry
from uuid import UUID
from strawberry.types import Info
from strawberry.scalars import JSON
from typing import TYPE_CHECKING

from app.core import ValidatedName
from app.core.field_types import StorageType
from app.features.nodes.graphql import NodeTypeType, CreateNodeInput, UpdateNodeInput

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

@strawberry.type(name="TemplateField")
class TemplateFieldType:
    """Represents a field within a Template."""
    id: UUID
    node: "NodeTypeType"
    field_type: FieldTypeType

    source: str | None
    default_value: JSON | None

    is_shared: bool
    is_unversioned: bool

    is_required: bool
    regex: str | None
    min_length: int | None
    max_length: int | None
    min_value: int | None
    max_value: int | None

@strawberry.input
class CreateTemplateFieldInput:
    """Input type for creating a TemplateField."""
    template_id: UUID
    field_type_id: UUID

    node: "CreateNodeInput"

    source: str | None = strawberry.UNSET
    default_value: JSON | None = strawberry.UNSET

    is_shared: bool | None = strawberry.UNSET
    is_unversioned: bool | None = strawberry.UNSET

    is_required: bool | None = strawberry.UNSET
    regex: str | None = strawberry.UNSET
    min_length: int | None = strawberry.UNSET
    max_length: int | None = strawberry.UNSET
    min_value: int | None = strawberry.UNSET
    max_value: int | None = strawberry.UNSET

@strawberry.input
class UpdateTemplateFieldInput:
    """Input type for updating a TemplateField."""
    id: UUID
    field_type_id: UUID | None = strawberry.UNSET

    node: "UpdateNodeInput | None" = strawberry.UNSET

    source: str | None = strawberry.UNSET
    default_value: JSON | None = strawberry.UNSET

    is_shared: bool | None = strawberry.UNSET
    is_unversioned: bool | None = strawberry.UNSET

    is_required: bool | None = strawberry.UNSET
    regex: str | None = strawberry.UNSET
    min_length: int | None = strawberry.UNSET
    max_length: int | None = strawberry.UNSET
    min_value: int | None = strawberry.UNSET
    max_value: int | None = strawberry.UNSET

@strawberry.type(name="Template")
class TemplateType:
    """Represents a Template with its fields."""
    id: UUID
    node: "NodeTypeType"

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
class CreateTemplateInput:
    """Input type for creating a Template."""
    node: "CreateNodeInput"

@strawberry.input
class UpdateTemplateInput:
    """Input type for updating a Template."""
    node: "UpdateNodeInput | None" = strawberry.UNSET
    fields: list[UpdateTemplateFieldInput] = strawberry.field(default_factory=list)
