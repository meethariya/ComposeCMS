import strawberry
from uuid import UUID
from strawberry.types import Info
from typing import TYPE_CHECKING
from app.core.exceptions import ValidationError

from .graphql import NodeTypeType, CreateNodeInput, UpdateNodeInput

if TYPE_CHECKING:
    from app.graphql import Context


@strawberry.type
class NodeQuery:

    @strawberry.field
    async def node(self, info: Info["Context"], id: UUID | None = None, path: str | None = None) -> NodeTypeType | None:
        if id is None and path is None:
            raise ValidationError("Either ID or Path must be provided.")
        if id is not None and path is not None:
            raise ValidationError("Provide either ID or Path only, not both.")

        if id is not None:
            return await info.context.services.nodes.get_by_id(id)
        elif path is not None:
            return await info.context.services.nodes.get_by_path(path)
        else:
            return None

    @strawberry.field
    async def nodes(self, info: Info["Context"], ids: list[UUID] | None = None, paths: list[str] | None = None) -> list[NodeTypeType]:
        if ids is None and paths is None:
            raise ValidationError("Either ID or Path must be provided.")
        if ids is not None and paths is not None:
            raise ValidationError("Provide either ID or Path only, not both.")

        if ids is not None:
            return await info.context.services.nodes.get_all_by_ids(ids)
        elif paths is not None:
            return await info.context.services.nodes.get_all_by_paths(paths)
        else:
            raise ValidationError("Invalid Input")


@strawberry.type
class NodeMutation:

    @strawberry.mutation
    async def create_node(self, info: Info["Context"], input: CreateNodeInput) -> NodeTypeType:
        return await info.context.services.nodes.create(input)

    @strawberry.mutation
    async def update_node(
        self,
        info: Info["Context"],
        id: UUID,
        input: UpdateNodeInput,
    ) -> NodeTypeType | None:
        return await info.context.services.nodes.update(id, input)

    @strawberry.mutation
    async def delete_node(self, info: Info["Context"], id: UUID) -> bool:
        return await info.context.services.nodes.delete(id)

    @strawberry.mutation
    async def move_node(
        self,
        info: Info["Context"],
        node_id: UUID,
        parent_id: UUID
    ) -> NodeTypeType:
        return await info.context.services.nodes.move(node_id, parent_id)

    @strawberry.mutation
    async def copy_node(
        self,
        info: Info["Context"],
        node_id: UUID,
        parent_id: UUID
    ) -> NodeTypeType:
        return await info.context.services.copy.copy(node_id, parent_id)
