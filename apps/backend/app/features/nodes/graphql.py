from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

import strawberry
from strawberry.types import Info

from app.core import ValidatedName
from app.core.field_types import NodeType

if TYPE_CHECKING:
    from app.graphql import Context


@strawberry.type(name="Node")
class NodeTypeType:
    """Represents a single Content tree node."""

    id: UUID
    name: str
    display_name: str
    description: str | None
    path: str
    sort_order: int
    node_type: "NodeType"

    parent_id: UUID | None

    @strawberry.field
    async def parent(self, info: Info["Context"]) -> "NodeTypeType | None":
        """Returns the parent of this item, if it exists."""
        if self.parent_id is None:
            return None
        return await info.context.services.nodes.get_by_id(self.parent_id)

    @strawberry.field
    async def children(self, info: Info["Context"]) -> "list[NodeTypeType]":
        """Returns the children of this item."""
        return await info.context.services.nodes.get_children(self.id)

    has_children: bool

    created_at: datetime
    updated_at: datetime


@strawberry.input(name="CreateNodeInput")
class CreateNodeInput:
    """Input type for creating a Node"""

    name: ValidatedName
    display_name: str | None = strawberry.UNSET
    description: str | None = strawberry.UNSET
    sort_order: int | None = strawberry.UNSET
    parent_id: UUID | None = strawberry.UNSET
    node_type: NodeType | None = strawberry.UNSET


@strawberry.input(name="UpdateNodeInput")
class UpdateNodeInput:
    """Input type for updating a Node"""

    name: ValidatedName | None = strawberry.UNSET
    display_name: str | None = strawberry.UNSET
    description: str | None = strawberry.UNSET
    sort_order: int | None = strawberry.UNSET
