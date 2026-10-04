from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

import strawberry
from strawberry import Info

from app.features.nodes.graphql import CreateNodeInput, NodeTypeType, UpdateNodeInput
from app.features.rendering.graphql import RenderingType

if TYPE_CHECKING:
    from app.graphql import Context


@strawberry.type(name="Placeholder")
class PlaceholderType:
    id: UUID

    node_id: UUID
    node: "NodeTypeType"

    key: str

    @strawberry.field
    async def allowed_renderings(self, info: Info["Context"]) -> list["RenderingType"]:
        return await info.context.services.placeholder.get_allowed_renderings(self.id)

    created_at: datetime
    updated_at: datetime


@strawberry.input
class CreatePlaceholderInput:
    node: "CreateNodeInput"
    key: str


@strawberry.input
class UpdatePlaceholderInput:
    node: "UpdateNodeInput | None" = strawberry.UNSET
    key: str | None = strawberry.UNSET
    allowed_rendering_ids: list[UUID] | None = strawberry.UNSET
