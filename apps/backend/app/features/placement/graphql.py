from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING
from uuid import UUID

import strawberry
from strawberry.scalars import JSON

from app.core.exceptions import NotFoundError
from app.features.items.graphql import ItemType
from app.features.rendering.graphql import RenderingType

if TYPE_CHECKING:
    from app.graphql.context import Context


@strawberry.type(name="Placement")
class PlacementType:
    id: UUID

    item_id: UUID

    @strawberry.field
    async def item(self, info: strawberry.Info["Context"]) -> "ItemType":
        item = await info.context.services.items.get_by_id(self.item_id)
        if item is None:
            raise NotFoundError("Item not found", field="item")
        return item

    rendering_id: UUID

    @strawberry.field
    async def rendering(self, info: strawberry.Info["Context"]) -> "RenderingType":
        rendering = await info.context.services.rendering.get_by_id(self.rendering_id)
        if rendering is None:
            raise NotFoundError("Rendering not found", field="rendering")
        return rendering

    placeholder_key: str

    datasource_id: UUID | None

    @strawberry.field
    async def datasource(self, info: strawberry.Info["Context"]) -> "ItemType | None":
        if self.datasource_id is None:
            return None
        return await info.context.services.items.get_by_id(self.datasource_id)

    params: JSON | None

    sort_order: int

    created_at: datetime
    updated_at: datetime


@strawberry.enum
class PlacementPosition(Enum):
    FIRST = "FIRST"
    LAST = "LAST"
    AFTER = "AFTER"


@strawberry.input
class PlacementOrder:
    position: "PlacementPosition"
    anchor_placement: UUID | None = strawberry.UNSET


@strawberry.input
class CreatePlacementInput:
    item_id: UUID
    rendering_id: UUID
    placeholder_key: str
    datasource_id: UUID | None = strawberry.UNSET
    order: "PlacementOrder"


@strawberry.input
class UpdatePlacementInput:
    item_id: UUID | None = strawberry.UNSET
    rendering_id: UUID | None = strawberry.UNSET
    placeholder_key: str | None = strawberry.UNSET
    datasource_id: UUID | None = strawberry.UNSET
    order: "PlacementOrder | None" = strawberry.UNSET


@strawberry.input
class CopyPlacementInput:
    item_id: UUID
    placeholder_key: str
    order: "PlacementOrder"
