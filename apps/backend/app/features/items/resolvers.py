from typing import TYPE_CHECKING
from uuid import UUID

import strawberry
from strawberry.types import Info

from app.core.exceptions import ValidationError

from .graphql import ItemFieldInput, ItemFieldType, ItemInput, ItemType, UpdateItemInput

if TYPE_CHECKING:
    from app.graphql import Context


@strawberry.type
class ItemQuery:
    @strawberry.field
    async def item(
        self, info: Info["Context"], node_id: UUID | None = None, path: str | None = None
    ) -> "ItemType | None":
        if node_id is None and path is None:
            raise ValidationError("Either ID or Path must be provided.", field="NodeId/Path")
        if node_id is not None and path is not None:
            raise ValidationError("Provide either ID or Path only, not both.")

        if node_id is not None:
            return await info.context.services.items.get_by_node_id(node_id)
        elif path is not None:
            return await info.context.services.items.get_by_path(path)
        else:
            return None


@strawberry.type
class ItemMutation:
    @strawberry.mutation
    async def create_item(self, info: Info["Context"], input: "ItemInput") -> "ItemType":
        return await info.context.services.items.create(input)

    @strawberry.mutation
    async def update_item(
        self,
        info: Info["Context"],
        item_node_id: UUID,
        input: "UpdateItemInput",
    ) -> "ItemType | None":
        return await info.context.services.items.update(item_node_id, input)

    @strawberry.mutation
    async def delete_item(self, info: Info["Context"], id: UUID) -> bool:
        return await info.context.services.items.delete(id)

    @strawberry.mutation
    async def publish(
        self,
        info: Info["Context"],
        item_id: UUID | None = None,
        node_id: UUID | None = None,
        path: str | None = None,
    ) -> bool:
        if node_id is None and path is None and item_id is None:
            raise ValidationError("Either Node ID or Path or Item ID must be provided.")
        if node_id is not None and path is not None and item_id is None:
            raise ValidationError("Provide either Node ID, Path or Item ID only, not all.")

        if node_id is not None and path is not None:
            raise ValidationError("Provide either Node ID or Path only, not both.")
        if node_id is not None and item_id is not None:
            raise ValidationError("Provide either Node ID or Item ID only, not both.")
        if item_id is not None and path is not None:
            raise ValidationError("Provide either Item ID or Path only, not both.")

        if node_id is not None:
            return await info.context.services.items.publish_by_node_id(
                node_id, info.context.edge_services.published_pages
            )
        elif item_id is not None:
            return await info.context.services.items.publish_by_item_id(
                item_id, info.context.edge_services.published_pages
            )
        elif path is not None:
            return await info.context.services.items.publish_by_path(
                path, info.context.edge_services.published_pages
            )
        else:
            return False


@strawberry.type
class ItemFieldQuery:
    @strawberry.field
    async def item_field(self, info: Info["Context"], id: UUID) -> "ItemFieldType | None":
        return await info.context.services.item_fields.get(id)


@strawberry.type
class ItemFieldMutation:
    @strawberry.mutation
    async def create_item_field(
        self, info: Info["Context"], input: "ItemFieldInput"
    ) -> "ItemFieldType":
        return await info.context.services.item_fields.create(input)

    @strawberry.mutation
    async def update_item_field(
        self,
        info: Info["Context"],
        id: UUID,
        input: "ItemFieldInput",
    ) -> "ItemFieldType | None":
        return await info.context.services.item_fields.update(id, input)
