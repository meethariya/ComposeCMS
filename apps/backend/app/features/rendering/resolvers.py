from typing import TYPE_CHECKING
from uuid import UUID

import strawberry
from strawberry import Info

from app.core.exceptions import ValidationError
from app.features.items.graphql import ItemType

from .graphql import CreateRenderingInput, RenderingType, UpdateRenderingInput

if TYPE_CHECKING:
    from app.graphql import Context


@strawberry.type
class RenderingQuery:
    @strawberry.field
    async def rendering(
        self,
        info: Info["Context"],
        node_id: UUID | None = None,
        id: UUID | None = None,
        path: str | None = None,
    ) -> "RenderingType | None":
        if node_id is None and path is None and id is None:
            raise ValidationError("Either Node ID or Path or ID must be provided.")
        if node_id is not None and path is not None and id is None:
            raise ValidationError("Provide either Node ID, Path or ID only, not all.")

        if node_id is not None and path is not None:
            raise ValidationError("Provide either Node ID or Path only, not both.")
        if node_id is not None and id is not None:
            raise ValidationError("Provide either Node ID or ID only, not both.")
        if id is not None and path is not None:
            raise ValidationError("Provide either ID or Path only, not both.")

        if node_id is not None:
            return await info.context.services.rendering.get_by_node_id(node_id)
        elif id is not None:
            return await info.context.services.rendering.get_by_id(id)
        elif path is not None:
            return await info.context.services.rendering.get_by_path(path)
        else:
            return None

    @strawberry.field
    async def renderings(
        self,
        info: Info["Context"],
        node_ids: list[UUID] | None = None,
        ids: list[UUID] | None = None,
        paths: list[str] | None = None,
    ) -> "list[RenderingType]":
        if node_ids is None and paths is None and ids is None:
            raise ValidationError("Either Node IDs or Paths or IDs must be provided.")
        if node_ids is not None and paths is not None and ids is None:
            raise ValidationError("Provide either Node IDs, Paths or IDs only, not all.")

        if node_ids is not None and paths is not None:
            raise ValidationError("Provide either Node IDs or Paths only, not both.")
        if node_ids is not None and ids is not None:
            raise ValidationError("Provide either Node IDs or IDs only, not both.")
        if ids is not None and paths is not None:
            raise ValidationError("Provide either IDs or Paths only, not both.")

        if node_ids is not None:
            return await info.context.services.rendering.get_by_node_ids(node_ids)
        elif ids is not None:
            return await info.context.services.rendering.get_by_ids(ids)
        elif paths is not None:
            return await info.context.services.rendering.get_by_paths(paths)
        else:
            return []

    @strawberry.field
    async def get_valid_datasource_items(
        self,
        info: Info["Context"],
        node_id: UUID,
    ) -> list["ItemType"] | None:
        rendering = await info.context.services.rendering.get_by_node_id(node_id)
        if rendering is None or rendering.datasource_template_id is None:
            return None
        return await info.context.services.items.get_by_template_id(
            rendering.datasource_template_id
        )


@strawberry.type
class RenderingMutation:
    @strawberry.mutation
    async def create_rendering(
        self, info: Info["Context"], input: "CreateRenderingInput"
    ) -> "RenderingType":
        return await info.context.services.rendering.create(input)

    @strawberry.mutation
    async def update_rendering(
        self,
        info: Info["Context"],
        rendering_node_id: UUID,
        input: "UpdateRenderingInput",
    ) -> "RenderingType | None":
        return await info.context.services.rendering.update(rendering_node_id, input)

    @strawberry.mutation
    async def delete_rendering(self, info: Info["Context"], id: UUID) -> bool:
        return await info.context.services.rendering.delete(id)
