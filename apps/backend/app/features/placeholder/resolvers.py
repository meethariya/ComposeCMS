from typing import TYPE_CHECKING
from uuid import UUID

import strawberry
from strawberry import Info

from app.core.exceptions import ValidationError

from .graphql import CreatePlaceholderInput, PlaceholderType, UpdatePlaceholderInput

if TYPE_CHECKING:
    from app.graphql import Context


@strawberry.type
class PlaceholderQuery:
    @strawberry.field
    async def placeholder(
        self,
        info: Info["Context"],
        node_id: UUID | None = None,
        id: UUID | None = None,
        path: str | None = None,
        key: str | None = None,
    ) -> "PlaceholderType | None":
        if node_id is None and path is None and id is None and key is None:
            raise ValidationError("Either Node ID or Path or ID or Key must be provided.")
        if node_id is not None and path is not None and id is None and key is None:
            raise ValidationError("Provide either Node ID, Path or ID only, not all.")

        if node_id is not None and path is not None:
            raise ValidationError("Provide either Node ID or Path only, not both.")
        if node_id is not None and id is not None:
            raise ValidationError("Provide either Node ID or ID only, not both.")
        if id is not None and path is not None:
            raise ValidationError("Provide either ID or Path only, not both.")
        if key is not None and (node_id is not None or path is not None or id is not None):
            raise ValidationError("Provide either Key only, not combined with other identifiers.")

        if node_id is not None:
            return await info.context.services.placeholder.get_by_node_id(node_id)
        elif id is not None:
            return await info.context.services.placeholder.get_by_id(id)
        elif path is not None:
            return await info.context.services.placeholder.get_by_path(path)
        elif key is not None:
            return await info.context.services.placeholder.get_by_key(key)
        else:
            return None


@strawberry.type
class PlaceholderMutation:
    @strawberry.mutation
    async def create_placeholder(
        self, info: Info["Context"], input: "CreatePlaceholderInput"
    ) -> "PlaceholderType":
        return await info.context.services.placeholder.create(input)

    @strawberry.mutation
    async def update_placeholder(
        self,
        info: Info["Context"],
        placeholder_node_id: UUID,
        input: "UpdatePlaceholderInput",
    ) -> "PlaceholderType | None":
        return await info.context.services.placeholder.update(placeholder_node_id, input)

    @strawberry.mutation
    async def delete_placeholder(self, info: Info["Context"], id: UUID) -> bool:
        return await info.context.services.placeholder.delete(id)
