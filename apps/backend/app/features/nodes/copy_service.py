import posixpath
from uuid import UUID
from typing import Callable, Awaitable
from sqlalchemy.orm import selectinload

from app.features.items.service import ItemService
from app.features.templates.service import TemplateService
from app.core.field_types.base import NodeType

from .models import Node
from .graphql import NodeTypeType
from .repository import NodeRepository
from .util import NodeUtil
from .mapper import model_to_schema


class CopyService:
    def __init__(self, node_repository: NodeRepository, node_util: NodeUtil, item_service: ItemService, template_service: TemplateService):
        self.node_repository = node_repository
        self.node_util = node_util
        self.item_service = item_service
        self.template_service = template_service
        self.copy_handlers: dict[NodeType, Callable[[UUID, Node], Awaitable[None]]] = {
            NodeType.ITEM: self.item_service.copy,
            NodeType.TEMPLATE: self.template_service.copy,
            NodeType.FOLDER: self.copy_folder,
        }

    async def _recursive_copy(self, node: Node, parent: Node, is_root: bool = False) -> Node:
        """Recursively copies items and it's children using DFS approach."""

        # get name for new node
        new_name = await self.node_util.determine_name(node.name, parent.id) if is_root else node.name

        # determine new path
        new_path = posixpath.join(parent.path, new_name)

        # create new Node object
        new_node = self.node_util.clone_model_instance(node, set([
            "id",
            "created_at",
            "updated_at",
            "name",
            "path",
            "parent_id"
            ])
        )

        # update props of new fields
        new_node.name = new_name
        new_node.path = new_path
        new_node.parent_id = parent.id

        # save in DB to get UUID.
        new_node = await self.node_repository.create(new_node)

        # run logic for copying respective nodeTypes
        await self.copy_handlers[new_node.node_type](node.id, new_node)

        # DFS
        children = await self.node_repository.get_children(node.id)
        for child in children:
            await self._recursive_copy(child.node, new_node)

        return new_node

    async def copy(self, node_id: UUID, parent_id: UUID) -> NodeTypeType:
        """Copy a node and its subtree, under different parent."""

        if node_id == parent_id:
            raise ValueError("Invalid copy action.")

        node = await self.node_repository.get_by_id_with_has_children(node_id, selectinload(Node.parent))
        parent = await self.node_repository.get_by_id(parent_id)

        if node is None:
            raise ValueError("Node not found")

        if parent is None:
            raise ValueError("Parent not found")

        if parent.path.startswith(node.node.path + "/"):
            raise ValueError("Cannot copy a node into its own descendants")

        new_node = await self._recursive_copy(node.node, parent, True)
        await self.node_repository.db.commit()

        return model_to_schema(new_node, node.has_children)

    async def copy_folder(self, original_node_id: UUID, new_node: Node) -> None:
        pass
