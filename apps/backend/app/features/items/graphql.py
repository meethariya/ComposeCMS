from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

import strawberry
from strawberry.scalars import JSON
from strawberry.types import Info

from app.core.exceptions import NotFoundError
from app.features.edge.graphql import PageJSON
from app.features.layout.graphql import LayoutType
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType, UpdateNodeInput
from app.features.presentation.graphql import PresentationJSON
from app.features.templates.graphql import TemplateFieldType, TemplateType

if TYPE_CHECKING:
    from app.graphql import Context


@strawberry.type(name="Item")
class ItemType:
    """Represents an item."""

    id: UUID
    node_id: UUID
    node: "NodeTypeType"

    template_id: UUID

    @strawberry.field
    async def template(self, info: Info["Context"]) -> "TemplateType":
        """Returns the template associated with this item."""
        template = await info.context.services.templates.get_by_id(self.template_id)
        if not template:
            raise NotFoundError("Template not found", field="template")
        return template

    @strawberry.field
    async def groups(self, info: Info["Context"]) -> list["ItemFieldGroup"]:
        """Returns the fields associated with this item."""

        return await info.context.services.items.get_effective_field_groups(self.id)

    @strawberry.field
    async def layout(self, info: Info["Context"]) -> "LayoutType | None":
        return await info.context.services.items.get_effective_layout(self.template_id)

    @strawberry.field
    async def presentation(self, info: Info["Context"]) -> "PresentationJSON | None":
        presentation = await info.context.services.presentation.get_by_item_id(self.id)
        if presentation is None:
            return None
        return PresentationJSON(presentation)

    @strawberry.field
    async def page(self, info: Info["Context"]) -> PageJSON | None:
        page = await info.context.services.items.get_page(self.id)
        return PageJSON(page) if page is not None else None

    created_at: datetime
    updated_at: datetime

    published_at: datetime | None


@strawberry.type(name="ItemField")
class ItemFieldType:
    """Represents an item field; a missing ID means it has not been persisted."""

    id: UUID | None

    item_id: UUID

    template_field_id: UUID
    template_field: "TemplateFieldType"

    value: JSON | None
    created_at: datetime | None
    updated_at: datetime | None


@strawberry.type(name="ItemFieldGroup")
class ItemFieldGroup:
    """Represents a node/group containing set of fields"""

    node: "NodeTypeType"

    fields: list["ItemFieldType"]


@strawberry.input(name="ItemInput")
class ItemInput:
    """Input type for creating an item."""

    node: "CreateNodeInput"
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

    template_field_id: UUID
    value: JSON | None = strawberry.UNSET


@strawberry.input(name="UpdateItemInput")
class UpdateItemInput:
    """Input type for updating an item along with its fields."""

    node: "UpdateNodeInput | None" = strawberry.UNSET

    fields: list["UpdateItemFieldInput"] | None = strawberry.UNSET


@strawberry.input
class PublishItemInput:
    """Input type for publishing an item."""

    node_id: UUID | None = strawberry.UNSET
    item_id: UUID | None = strawberry.UNSET
    path: str | None = strawberry.UNSET

    include_datasources: bool = False
    include_children: bool = False
