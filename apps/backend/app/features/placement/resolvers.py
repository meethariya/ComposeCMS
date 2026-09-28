from typing import TYPE_CHECKING
from uuid import UUID

import strawberry
from strawberry import Info

from .graphql import PlacementType, CreatePlacementInput, UpdatePlacementInput

if TYPE_CHECKING:
    from app.graphql import Context

@strawberry.type
class PlacementQuery:

    @strawberry.field
    async def placement(
        self,
        info: Info["Context"],
        id: UUID
    ) -> "PlacementType | None":
        return await info.context.services.placements.get_by_id(id)

    @strawberry.field
    async def placements_of_item(
        self,
        info: Info["Context"],
        item_id: UUID
    ) -> list["PlacementType"]:
        return await info.context.services.placements.get_by_item_id(item_id)

@strawberry.type
class PlacementMutation:

    @strawberry.mutation
    async def create_placement(self, info: Info["Context"], input: "CreatePlacementInput") -> "PlacementType":
        return await info.context.services.placements.create(input)

    @strawberry.mutation
    async def update_placement(
        self,
        info: Info["Context"],
        id: UUID,
        input: "UpdatePlacementInput",
    ) -> "PlacementType | None":
        return await info.context.services.placements.update(id, input)

    @strawberry.mutation
    async def copy_placement(
        self,
        info: Info["Context"],
        id: UUID,
        placeholder_key: str,
        item_id: UUID
    ) -> "PlacementType":
        return await info.context.services.placements.copy(id, placeholder_key, item_id)

    @strawberry.mutation
    async def delete_placement(self, info: Info["Context"], id: UUID) -> bool:
        return await info.context.services.placements.delete(id)
