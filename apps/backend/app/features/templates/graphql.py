from datetime import datetime
from typing import TYPE_CHECKING, Annotated
from uuid import UUID

import strawberry
from strawberry.scalars import JSON
from strawberry.types import Info

from app.features.field_types.graphql import FieldTypeType
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType, UpdateNodeInput

if TYPE_CHECKING:
    from app.features.layout.graphql import LayoutType
    from app.graphql import Context


@strawberry.type(name="TemplateField")
class TemplateFieldType:
    """Represents a field within a Template."""

    id: UUID
    node: NodeTypeType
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

    created_at: datetime
    updated_at: datetime


@strawberry.input
class CreateTemplateFieldInput:
    """Input type for creating a TemplateField."""

    field_type_id: UUID

    node: CreateNodeInput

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

    id: UUID | None = strawberry.UNSET
    field_type_id: UUID | None = strawberry.UNSET

    node: UpdateNodeInput | None = strawberry.UNSET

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


@strawberry.type(name="TemplateFieldGroup")
class TemplateFieldGroupType:
    node: NodeTypeType

    @strawberry.field
    async def fields(self, info: Info["Context"]) -> list["TemplateFieldType"]:
        return await info.context.services.templates.get_fields(self.node.id)


@strawberry.type(name="Template")
class TemplateType:
    """Represents a Template with its fields."""

    id: UUID
    node: NodeTypeType

    @strawberry.field
    async def groups(self, info: Info["Context"]) -> list["TemplateFieldGroupType"]:
        return await info.context.services.templates.get_groups(self.node.id)

    @strawberry.field
    async def effective_groups(self, info: Info["Context"]) -> list["TemplateFieldGroupType"]:
        return await info.context.services.templates.get_effective_groups(self.id)

    @strawberry.field
    async def base_templates(self, info: Info["Context"]) -> list["TemplateType"]:
        """Returns the base templates associated with this Template."""
        return await info.context.services.templates.get_base_templates(self.id)

    layout_id: UUID | None

    @strawberry.field
    async def layout(
        self, info: Info["Context"]
    ) -> Annotated["LayoutType", strawberry.lazy("app.features.layout.graphql")] | None:
        if self.layout_id is None:
            return None
        return await info.context.services.layout.get_by_id(self.layout_id)

    created_at: datetime
    updated_at: datetime


@strawberry.input
class UpdateTemplateInput:
    """Input type for updating a Template."""

    node: UpdateNodeInput | None = strawberry.UNSET
    base_templates: list[UUID] | None = strawberry.UNSET
    layout_id: UUID | None = strawberry.UNSET


@strawberry.input
class TemplateDesignerFieldInput:
    """Input type for creating/updating template fields"""

    id: UUID | None = None
    name: str
    field_type_id: UUID
    source: str | None = None
    is_shared: bool
    is_unversioned: bool


@strawberry.input
class TemplateDesignerGroupInput:
    """Input type for creating/updating template groups"""

    id: UUID | None = None
    name: str
    fields: list["TemplateDesignerFieldInput"]


@strawberry.input
class TemplateDesignerInput:
    """Input type for creating/updating groups and fields under a template."""

    template_id: UUID

    groups: list["TemplateDesignerGroupInput"]
