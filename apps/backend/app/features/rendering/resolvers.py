from typing import TYPE_CHECKING
from uuid import UUID

import strawberry
from strawberry import Info

from app.core.exceptions import ValidationError
from .graphql import RenderingType, CreateRenderingInput, UpdateRenderingInput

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
        path: str | None = None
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

@strawberry.type
class RenderingMutation:

    @strawberry.mutation
    async def create_rendering(self, info: Info["Context"], input: "CreateRenderingInput") -> "RenderingType":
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
