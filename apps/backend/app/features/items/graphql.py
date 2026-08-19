import strawberry
from datetime import datetime
from uuid import UUID
from strawberry.types import Info
from strawberry.scalars import JSON
from typing import TYPE_CHECKING, List

from app.features.templates.graphql import TemplateType, TemplateFieldType
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType, UpdateNodeInput

if TYPE_CHECKING:
    from app.graphql import Context

@strawberry.type(name="Item")
class ItemType:
    """Represents an item."""
    id: UUID
    node: NodeTypeType

    template_id: UUID
    @strawberry.field
    async def template(self, info: Info["Context"]) -> "TemplateType":
        """Returns the template associated with this item."""
        template = await info.context.services.templates.get_by_id(self.template_id)
        if not template:
            raise ValueError("Template not found")
        return template

    @strawberry.field
    async def fields(self, info: Info["Context"]) -> List["ItemFieldType"]:
        """Returns the fields associated with this item."""

        return await info.context.services.item_fields.get_by_item_id(self.id)

    created_at: datetime
    updated_at: datetime

@strawberry.type(name="ItemField")
class ItemFieldType:
    """Represents a field within an item."""
    id: UUID

    item_id: UUID

    template_field_id: UUID
    template_field: "TemplateFieldType"

    value: JSON | None
    created_at: datetime
    updated_at: datetime

@strawberry.input(name="ItemInput")
class ItemInput:
    """Input type for creating an item."""
    node: CreateNodeInput
    template_id: UUID

@strawberry.input(name="ItemFieldInput")
class ItemFieldInput:
    """Input type for creating or updating an item's field"""
    item_id: UUID
    template_field_id: UUID
    value: JSON | None

@strawberry.input(name="UpdateItemFieldInput")
class UpdateItemFieldInput:
    """Input type for updating an item field"""
    id: UUID
    value: JSON | None = strawberry.UNSET

@strawberry.input(name="UpdateItemInput")
class UpdateItemInput:
    """Input type for updating an item along with its fields."""
    node: UpdateNodeInput | None = strawberry.UNSET

    fields: List["UpdateItemFieldInput"] | None = strawberry.UNSET
