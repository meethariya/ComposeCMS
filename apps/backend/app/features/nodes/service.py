import posixpath
from uuid import UUID
from typing import TYPE_CHECKING

from strawberry import UNSET
from sqlalchemy.orm import selectinload

from app.core.validators import validate_node_name
from .repository import NodeRepository
from .graphql import CreateNodeInput, NodeTypeType, UpdateNodeInput
from .mapper import model_to_schema, create_input_to_model

if TYPE_CHECKING:
    from .models import Node

class NodeService:
    def __init__(self, node_repository: NodeRepository):
        self.node_repository = node_repository

    async def _generate_path(self, node: Node) -> str:
        """Generates path for node using parent's path"""
        parent_path = "/"
        if node.parent_id:
            parent_node = await self.node_repository.get_by_id(node.parent_id)
            if not parent_node:
                raise ValueError("Parent node not found")
            else:
                parent_path = parent_node.path + "/"
        return posixpath.join(parent_path, node.name)

    async def _rename(self, node: Node, name: str) -> Node:
        """Rename a node if it exists. Update its paths and paths of its decendants"""

        if node.name == name:
            return node

        validate_node_name(name)

        if await self.node_repository.has_sibling_with_name(node, name, None):
            raise ValueError("Duplicate name under same parent cannot be resolved")

        old_path = node.path
        head, _ = posixpath.split(old_path)
        new_path = posixpath.join(head, name)

        node.name = name
        node.path = new_path

        await self._change_descendants_paths(old_path, new_path)

        return node

    async def _change_descendants_paths(self, old_path: str, new_path: str) -> None:
        """Change the path of all descendants"""
        descendants = await self.node_repository.get_descendants(old_path)

        for descendant in descendants:
            descendant.node.path = descendant.node.path.replace(old_path, new_path, 1)

    async def create(self, node: CreateNodeInput) -> NodeTypeType:
        """Creates a node its fields and also sets default value if present."""

        validate_node_name(node.name)
        node_model = create_input_to_model(node)

        # set node path
        node_model.path = await self._generate_path(node_model)

        # create node
        node_model = await self.node_repository.create(node_model)

        await self.node_repository.db.commit()
        return model_to_schema(node_model)

    async def get_by_id(self, id: UUID) -> NodeTypeType | None:
        """Returns the node with the given ID, or None if it doesn't exist."""
        model = await self.node_repository.get_by_id_with_has_children(id)
        return model_to_schema(model.node, model.has_children) if model else None

    async def get_by_path(self, path: str) -> NodeTypeType | None:
        """Returns the node with the given path, or None if it doesn't exist"""
        model = await self.node_repository.get_by_path(path)
        return model_to_schema(model.node, model.has_children) if model else None

    async def get_children(self, id: UUID) -> list[NodeTypeType]:
        """Returns the children of the given node."""
        models = await self.node_repository.get_children(id)
        return [model_to_schema(model.node, model.has_children) for model in models]

    async def update(self, id: UUID, node: UpdateNodeInput) -> NodeTypeType | None:
        """Updates a node"""
        model = await self.node_repository.get_by_id_with_has_children(id)

        if not model:
            return None

        node_model, has_children = model.node, model.has_children

        # update name and path if name has changed
        if node.name and node_model.name != node.name:
            await self._rename(node_model, node.name)

        if node.display_name is not UNSET:
            node_model.display_name = node.display_name or node_model.name

        if node.description is not UNSET:
            node_model.description = node.description

        if node.sort_order:
            node_model.sort_order = node.sort_order

        node_model = await self.node_repository.update(node_model)
        await self.node_repository.db.commit()
        return model_to_schema(node_model, has_children)

    async def delete(self, id: UUID) -> bool:
        """Deletes an node and its fields."""
        node = await self.node_repository.get_by_id(id)

        if not node:
            return False

        await self.node_repository.delete(node)
        await self.node_repository.db.commit()
        return True

    async def move(self, node_id: UUID, parent_id: UUID) -> NodeTypeType:
        if node_id == parent_id:
            raise ValueError("Invalid move operation.")

        node = await self.node_repository.get_by_id(node_id, selectinload(Node.parent))
        parent = await self.node_repository.get_by_id(parent_id)

        if node is None:
            raise ValueError("Node not found.")
        if parent is None:
            raise ValueError("Parent not found.")

        if node.parent is None:
            raise ValueError("Cannot move root node.")

        if node.parent_id == parent.id:
            return model_to_schema(node)

        if await self.node_repository.has_sibling_with_name(node, node.name, parent.id):
            raise ValueError("Duplicate name under same parent cannot be resolved.")

        if parent.path.startswith(node.path + "/"):
            raise ValueError("Cannot move a node into its own descendant.")

        old_path = node.path
        new_path = posixpath.join(parent.path, node.name)

        node.parent_id = parent.id
        node.path = new_path

        await self._change_descendants_paths(old_path, new_path)

        await self.node_repository.db.commit()
        await self.node_repository.db.refresh(node)

        return model_to_schema(node)
