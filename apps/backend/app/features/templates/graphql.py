import strawberry
from uuid import UUID

@strawberry.type(name="FieldType")
class FieldTypeType:
    """Represents a field type for Templates."""
    id: UUID
    name: str

@strawberry.type(name="TemplateField")
class TemplateFieldType:
    """Represents a field within a Template."""
    id: UUID

    field_type: FieldTypeType

    name: str
    description: str | None

    source: str | None
    default_value: str | None

    sort_order: int
    is_required: bool
    is_shared: bool
    is_unversioned: bool

@strawberry.type(name="Template")
class TemplateType:
    """Represents a Template with its fields."""
    id: UUID
    name: str
    description: str | None
    fields: list[TemplateFieldType]

@strawberry.input
class TemplateFieldInput:
    """Input type for creating or updating a TemplateField."""
    template_id: UUID
    field_type_id: UUID

    name: str
    description: str | None = None

    source: str | None = None
    default_value: str | None = None

    sort_order: int = 0

    is_required: bool = False
    is_shared: bool = False
    is_unversioned: bool = False

@strawberry.input
class TemplateInput:
    """Input type for creating or updating a Template."""
    name: str
    description: str | None = None
    fields: list[TemplateFieldInput] = strawberry.field(default_factory=list)

@strawberry.input
class FieldTypeInput:
    """Input type for creating or updating a FieldType."""
    name: str
