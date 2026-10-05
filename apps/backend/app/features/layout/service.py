from typing import override
from uuid import UUID

from strawberry import UNSET

from app.core.CopyableService import CopyableService, CopyContext
from app.core.exceptions import ConflictError, NotFoundError
from app.core.field_types.base import NodeType
from app.features.nodes.mapper import create_input_to_model
from app.features.nodes.util import NodeUtil
from app.features.placeholder.repository import PlaceholderRepository

from .graphql import CreateLayoutInput, LayoutType, UpdateLayoutInput
from .mapper import layout_model_to_type
from .models import Layout
from .repository import LayoutRepository


class LayoutService(CopyableService):
    node_types = frozenset({NodeType.LAYOUT})

    def __init__(
        self,
        layout_repository: LayoutRepository,
        placeholder_repository: PlaceholderRepository,
        node_util: NodeUtil,
    ):
        self.layout_repository = layout_repository
        self.placeholder_repository = placeholder_repository
        self.node_util = node_util

    async def create(self, input: CreateLayoutInput) -> LayoutType:

        # create the node
        node_model = create_input_to_model(input.node)
        node_model.node_type = NodeType.LAYOUT
        node = await self.node_util.create_node(node_model)

        layout_model = Layout(
            node=node,
            node_id=node.id,
        )

        layout_model = await self.layout_repository.create(layout_model)

        await self.layout_repository.db.commit()

        return layout_model_to_type(layout_model)

    async def get_by_id(self, id: UUID) -> LayoutType | None:
        layout = await self.layout_repository.get_by_id(id)
        if not layout:
            return None
        return layout_model_to_type(layout)

    async def get_by_node_id(self, node_id: UUID) -> LayoutType | None:
        layout = await self.layout_repository.get_by_node_id(node_id)
        if layout is None:
            return None
        return layout_model_to_type(layout)

    async def get_by_path(self, path: str) -> LayoutType | None:

        node_model = await self.node_util.get_by_path(path)
        if not node_model:
            raise NotFoundError("Node not found", field="Node")
        node = node_model[0]

        layout = await self.layout_repository.get_by_node_id(node.id)
        if layout is None:
            return None

        return layout_model_to_type(layout)

    async def get_by_ids(self, ids: list[UUID]) -> list[LayoutType]:
        layouts = await self.layout_repository.get_by_ids(ids)

        return [layout_model_to_type(layout) for layout in layouts]

    async def get_by_node_ids(self, node_ids: list[UUID]) -> list[LayoutType]:
        layouts = await self.layout_repository.get_by_node_ids(node_ids)

        return [layout_model_to_type(layout) for layout in layouts]

    async def get_by_paths(self, paths: list[str]) -> list[LayoutType]:
        node_models = await self.node_util.get_by_paths(paths)
        node_ids = list(map(lambda n: n.node.id, node_models))

        layouts = await self.layout_repository.get_by_node_ids(node_ids)

        return [layout_model_to_type(layout) for layout in layouts]

    async def update(self, layout_node_id: UUID, input: UpdateLayoutInput) -> LayoutType | None:
        layout = await self.layout_repository.get_by_node_id(layout_node_id)
        if layout is None:
            raise NotFoundError("Layout not found", field="Layout")

        if input.node:
            node = await self.node_util.update_node(layout.node, input.node)
            layout.node = node[0]

        if input.placeholder_ids is not UNSET:
            placeholder_ids = input.placeholder_ids
            if placeholder_ids is not None and len(placeholder_ids) != 0:
                placeholders = await self.placeholder_repository.get_by_ids(placeholder_ids)
                if len(placeholders) != len(placeholder_ids):
                    placeholders = await self.placeholder_repository.get_by_node_ids(
                        placeholder_ids
                    )
                    if len(placeholders) != len(placeholder_ids):
                        raise NotFoundError(
                            "Invalid placeholder IDs provided.", field="Placeholders"
                        )
                    placeholder_ids = list(map(lambda p: p.id, placeholders))

            await self.layout_repository.replace_placeholders(
                layout.id, placeholder_ids if placeholder_ids is not None else []
            )

        layout = await self.layout_repository.update(layout)

        await self.layout_repository.db.commit()

        return layout_model_to_type(layout)

    async def delete(self, id: UUID) -> bool:
        layout = await self.layout_repository.get_by_id(id)

        if not layout:
            return False

        await self.node_util.delete(layout.node)

        await self.layout_repository.db.commit()
        return True

    @override
    async def copy(self, context: CopyContext) -> None:
        """Copy a layout node"""

        # ensure the parent is a Folder only.
        parent_node = await self.node_util.get_by_id(context.parent_node_id)
        if not parent_node or parent_node[0].node_type != NodeType.FOLDER:
            raise ConflictError("Can copy a layout inside folder only.")

        layout_model = await self.layout_repository.get_by_node_id(context.original_node_id)

        if not layout_model:
            raise NotFoundError("Layout not found", field="Layout")

        # create new layout object
        new_layout = self.node_util.clone_model_instance(
            layout_model,
            set(
                [
                    "id",
                    "created_at",
                    "updated_at",
                    "node_id",
                ]
            ),
        )

        # update new node details
        new_layout.node_id = context.new_node.id

        # save in DB to get UUID.
        await self.layout_repository.create(new_layout)

        # add new records for placeholders
        layout_placeholder_ids = list(map(lambda p: p.id, layout_model.placeholders))
        await self.layout_repository.replace_placeholders(new_layout.id, layout_placeholder_ids)
