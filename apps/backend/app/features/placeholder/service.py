from typing import TYPE_CHECKING, override
from uuid import UUID

from sqlalchemy.orm import selectinload
from strawberry import UNSET

from app.core.CopyableService import CopyableService, CopyContext
from app.core.exceptions import ConflictError, NotFoundError
from app.core.field_types.base import NodeType
from app.features.nodes.mapper import create_input_to_model
from app.features.placement.util import PlacementUtil
from app.features.rendering.mapper import rendering_model_to_type

from .mapper import placeholder_model_to_type
from .models import Placeholder

if TYPE_CHECKING:
    from app.features.nodes.util import NodeUtil
    from app.features.rendering.graphql import RenderingType
    from app.features.rendering.repository import RenderingRepository

    from .graphql import CreatePlaceholderInput, PlaceholderType, UpdatePlaceholderInput
    from .repository import PlaceholderRepository


class PlaceholderService(CopyableService):
    node_types = frozenset({NodeType.PLACEHOLDER})

    def __init__(
        self,
        placeholder_repository: PlaceholderRepository,
        rendering_repository: RenderingRepository,
        node_util: NodeUtil,
    ):
        self.node_util = node_util
        self.placeholder_repository = placeholder_repository
        self.rendering_repository = rendering_repository

    async def create(self, input: CreatePlaceholderInput) -> PlaceholderType:

        await self.node_util.validate_placeholder_key(input.key)

        # create the node
        node_model = create_input_to_model(input.node)
        node_model.node_type = NodeType.PLACEHOLDER
        node = await self.node_util.create_node(node_model)

        placeholder_model = Placeholder(
            node=node,
            node_id=node.id,
            key=input.key,
        )

        placeholder_model = await self.placeholder_repository.create(placeholder_model)

        await self.placeholder_repository.db.commit()

        return placeholder_model_to_type(placeholder_model)

    async def get_by_id(self, id: UUID) -> PlaceholderType | None:
        placeholder = await self.placeholder_repository.get_by_id(id)

        if not placeholder:
            return None

        return placeholder_model_to_type(placeholder)

    async def get_by_node_id(self, node_id: UUID) -> PlaceholderType | None:
        placeholder = await self.placeholder_repository.get_by_node_id(node_id)
        if placeholder is None:
            return None
        return placeholder_model_to_type(placeholder)

    async def get_by_path(self, path: str) -> PlaceholderType | None:

        node_model = await self.node_util.get_by_path(path)
        if not node_model:
            raise NotFoundError("Node not found", field="Node")
        node = node_model[0]

        placeholder = await self.placeholder_repository.get_by_node_id(node.id)
        if placeholder is None:
            return None

        return placeholder_model_to_type(placeholder)

    async def get_by_key(self, key: str) -> PlaceholderType | None:
        key = PlacementUtil.base_placeholder_key(key.strip())
        placeholder = await self.placeholder_repository.get_by_key(key)
        if placeholder is None:
            return None
        return placeholder_model_to_type(placeholder)

    async def update(
        self, placeholder_node_id: UUID, input: UpdatePlaceholderInput
    ) -> PlaceholderType | None:
        placeholder = await self.placeholder_repository.get_by_node_id(placeholder_node_id)
        if placeholder is None:
            raise NotFoundError("Placeholder not found", field="Placeholder")

        if input.node:
            node = await self.node_util.update_node(placeholder.node, input.node)
            placeholder.node = node[0]

        if input.key and placeholder.key != input.key:
            await self.node_util.validate_placeholder_key(input.key)
            placeholder.key = input.key

        if input.allowed_rendering_ids is not UNSET:
            rendering_ids = input.allowed_rendering_ids
            if rendering_ids is not None and len(rendering_ids) != 0:
                renderings = await self.rendering_repository.get_by_ids(rendering_ids)
                if len(renderings) == 0:
                    renderings = await self.rendering_repository.get_by_node_ids(rendering_ids)
                    rendering_ids = list(map(lambda r: r.id, renderings))

                if len(rendering_ids) != len(renderings):
                    raise NotFoundError(
                        "Invalid rendering IDs provided.", field="Allowed renderings"
                    )

            await self.placeholder_repository.replace_allowed_renderings(
                placeholder.id, rendering_ids if rendering_ids is not None else []
            )

        placeholder = await self.placeholder_repository.update(placeholder)

        await self.placeholder_repository.db.commit()

        return placeholder_model_to_type(placeholder)

    async def delete(self, id: UUID) -> bool:
        placeholder = await self.placeholder_repository.get_by_id(id)

        if not placeholder:
            return False

        await self.node_util.delete(placeholder.node)

        await self.placeholder_repository.db.commit()
        return True

    async def get_allowed_renderings(self, placeholder_id: UUID) -> list[RenderingType]:
        placeholder = await self.placeholder_repository.get_by_id(
            placeholder_id, selectinload(Placeholder.allowed_renderings)
        )

        if not placeholder:
            return []

        return [rendering_model_to_type(rendering) for rendering in placeholder.allowed_renderings]

    @override
    async def copy(self, context: CopyContext) -> None:
        """Copy a placeholder node"""

        # ensure the parent is a Folder only.
        parent_node = await self.node_util.get_by_id(context.parent_node_id)
        if not parent_node or parent_node[0].node_type != NodeType.FOLDER:
            raise ConflictError("Can copy a placeholder inside folder only.")

        placeholder = await self.placeholder_repository.get_by_node_id(
            context.original_node_id, selectinload(Placeholder.allowed_renderings)
        )

        if not placeholder:
            raise NotFoundError("Placeholder not found", field="Placeholder")

        # create new Rendering object
        new_placeholder = self.node_util.clone_model_instance(
            placeholder,
            set(
                [
                    "id",
                    "created_at",
                    "updated_at",
                    "node_id",
                    "key",
                ]
            ),
        )

        # update new node details
        new_placeholder.node_id = context.new_node.id

        # update key
        new_key = placeholder.key + "-copied"
        await self.node_util.validate_placeholder_key(new_key)
        new_placeholder.key = new_key

        # save in DB to get UUID.
        new_placeholder = await self.placeholder_repository.create(new_placeholder)

        # add new records for allowed renderings
        allowed_rendering_ids = list(map(lambda r: r.id, placeholder.allowed_renderings))
        await self.placeholder_repository.replace_allowed_renderings(
            new_placeholder.id, allowed_rendering_ids
        )
