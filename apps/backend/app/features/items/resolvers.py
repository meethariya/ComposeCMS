import strawberry
from uuid import UUID
from strawberry.types import Info
from typing import TYPE_CHECKING

from .graphql import ItemType, ItemInput, ItemFieldType, ItemFieldInput, UpdateItemInput

if TYPE_CHECKING:
    from app.graphql import Context


@strawberry.type
class ItemQuery:

    @strawberry.field
    async def item(self, info: Info["Context"], node_id: UUID | None = None, path: str | None = None) -> ItemType | None:
        if node_id is None and path is None:
            raise ValueError("Either ID or Path must be provided.")
        if node_id is not None and path is not None:
            raise ValueError("Provide either ID or Path only, not both.")

        if node_id is not None:
            return await info.context.services.items.get_by_node_id(node_id)
        elif path is not None:
            return await info.context.services.items.get_by_path(path)
        else:
            return None


@strawberry.type
class ItemMutation:

    @strawberry.mutation
    async def create_item(self, info: Info["Context"], input: ItemInput) -> ItemType:
        return await info.context.services.items.create(input)

    @strawberry.mutation
    async def update_item(
        self,
        info: Info["Context"],
        id: UUID,
        input: UpdateItemInput,
    ) -> ItemType | None:
        return await info.context.services.items.update(id, input)

    @strawberry.mutation
    async def delete_item(self, info: Info["Context"], id: UUID) -> bool:
        return await info.context.services.items.delete(id)


@strawberry.type
class ItemFieldQuery:

    @strawberry.field
    async def item_fields(self, info: Info["Context"], item_id: UUID) -> list[ItemFieldType]:
        return await info.context.services.item_fields.get_by_item_id(item_id)

    @strawberry.field
    async def item_field(self, info: Info["Context"], id: UUID) -> ItemFieldType | None:
        return await info.context.services.item_fields.get(id)


@strawberry.type
class ItemFieldMutation:

    @strawberry.mutation
    async def create_item_field(self, info: Info["Context"], input: ItemFieldInput) -> ItemFieldType:
        return await info.context.services.item_fields.create(input)

    @strawberry.mutation
    async def update_item_field(
        self,
        info: Info["Context"],
        id: UUID,
        input: ItemFieldInput,
    ) -> ItemFieldType | None:
        return await info.context.services.item_fields.update(id, input)
