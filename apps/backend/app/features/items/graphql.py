import strawberry
from datetime import datetime
from uuid import UUID
from strawberry.types import Info
from strawberry.scalars import JSON
from typing import TYPE_CHECKING, List

from app.core import ValidatedName
from app.features.templates.graphql import TemplateType, TemplateFieldType

if TYPE_CHECKING:
    from app.graphql import Context

@strawberry.type(name="Item")
class ItemType:
    """Represents an item."""
    id: UUID
    name: str
    display_name: str
    description: str | None
    path: str
    sort_order: int

    template_id: UUID

    @strawberry.field
    async def template(self, info: Info["Context"]) -> "TemplateType":
        """Returns the template associated with this item."""
        template = await info.context.services.templates.get_by_id(self.template_id)
        if not template:
            raise ValueError("Template not found")
        return template

    parent_id: UUID | None

    @strawberry.field
    async def parent(self, info: Info["Context"]) -> "ItemType | None":
        """Returns the parent of this item, if it exists."""
        if self.parent_id is None:
            return None
        return await info.context.services.items.get_by_id(self.parent_id)

    created_at: datetime
    updated_at: datetime

    @strawberry.field
    async def fields(self, info: Info["Context"]) -> List["ItemFieldType"]:
        """Returns the fields associated with this item."""

        return await info.context.services.item_fields.get_by_item_id(self.id)

    @strawberry.field
    async def children(self, info: Info["Context"]) -> list["ItemType"]:
        """Returns the children of this item."""
        return await info.context.services.items.get_children(self.id)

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
    """Input type for creating or updating an item."""
    name: ValidatedName
    display_name: str | None
    description: str | None
    sort_order: int | None
    template_id: UUID
    parent_id: UUID | None

@strawberry.input(name="ItemFieldInput")
class ItemFieldInput:
    """Input type for creating or updating an item's field"""
    item_id: UUID
    template_field_id: UUID
    value: str | None

@strawberry.input(name="UpdateItemFieldInput")
class UpdateItemFieldInput:
    """Input type for updating an item field"""
    id: UUID
    value: JSON | None = strawberry.UNSET

@strawberry.input(name="UpdateItemInput")
class UpdateItemInput:
    """Input type for updating an item along with its fields."""
    name: ValidatedName | None = strawberry.UNSET
    display_name: str | None = strawberry.UNSET
    description: str | None = strawberry.UNSET
    sort_order: int | None = strawberry.UNSET

    fields: List["UpdateItemFieldInput"] | None = strawberry.UNSET
