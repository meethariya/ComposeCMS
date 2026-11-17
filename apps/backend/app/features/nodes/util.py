import asyncio
import posixpath
from typing import TYPE_CHECKING, Any, TypeVar
from uuid import UUID

from cloudinary import uploader
from sqlalchemy import inspect
from strawberry import UNSET

from app.core import validate_node_name
from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.core.field_types.base import NodeType
from app.core.validators import validate_rendering_name

from .graphql import UpdateNodeInput
from .models import Node
from .repository import NodeQueryResult, NodeRepository

if TYPE_CHECKING:
    from app.features.field_types.repository import FieldTypeRepository
    from app.features.media.repository import MediaRepository
    from app.features.placeholder.repository import PlaceholderRepository
    from app.features.rendering.repository import RenderingRepository
    from app.features.site.models import Site

T = TypeVar("T")


class NodeUtil:
    def __init__(
        self,
        node_repository: NodeRepository,
        field_type_repository: FieldTypeRepository,
        media_repository: MediaRepository,
        rendering_repository: RenderingRepository,
        placeholder_repository: PlaceholderRepository,
    ):
        self.node_repository = node_repository
        self.field_type_repository = field_type_repository
        self.media_repository = media_repository
        self.rendering_repository = rendering_repository
        self.placeholder_repository = placeholder_repository
        self.ALLOWED_PARENT_TYPES: dict[NodeType, set[NodeType]] = {
            NodeType.TEMPLATE_FIELD_GROUP: {NodeType.TEMPLATE},
            NodeType.TEMPLATE_FIELD: {NodeType.TEMPLATE_FIELD_GROUP},
            NodeType.TEMPLATE: {NodeType.FOLDER},
            NodeType.ITEM: {NodeType.FOLDER, NodeType.ITEM},
            NodeType.MEDIA: {NodeType.FOLDER},
            NodeType.RENDERING: {NodeType.FOLDER},
            NodeType.PLACEHOLDER: {NodeType.FOLDER},
            NodeType.LAYOUT: {NodeType.FOLDER},
            NodeType.SITE: {NodeType.FOLDER},
        }

    @classmethod
    def clone_model_instance(cls, instance: T, exclude_fields: set[str]) -> T:
        """Clones a flat SQLAlchemy 2.0 object, automatically skipping IDs,

        internal states, and any nested relationships.
        """
        model_class: type[T] = instance.__class__
        mapper = inspect(model_class)

        if instance is None or mapper is None:
            raise ValidationError("Invalid model")

        # 1. Dynamically find primary keys (ID) to ensure they are excluded
        pk_fields = {key.name for key in mapper.primary_key}
        full_exclude = pk_fields.union(exclude_fields)

        # 2. Extract column data while explicitly bypassing relationship fields
        clean_data: dict[str, Any] = {}
        for column in mapper.column_attrs:
            if column.key not in full_exclude:
                clean_data[column.key] = getattr(instance, column.key)

        # 3. Instantiate an entirely new, detached object
        return model_class(**clean_data)

    async def _generate_path(self, node: Node) -> str:
        """Generates path for node using parent's path"""
        parent_path = "/"
        if node.parent_id:
            parent_node = await self.node_repository.get_by_id(node.parent_id)
            if not parent_node:
                raise NotFoundError("Parent node not found", field="Parent node")
            else:
                parent_path = parent_node.path + "/"
        return posixpath.join(parent_path, node.name)

    async def _rename(self, node: Node, name: str) -> Node:
        """Rename a node if it exists. Update its paths and paths of its decendants"""

        if node.name == name:
            return node

        validate_node_name(name)

        if await self.node_repository.has_sibling_with_name(node, name, None):
            raise ConflictError("Duplicate name under same parent cannot be resolved")

        old_path = node.path
        head, _ = posixpath.split(old_path)
        new_path = posixpath.join(head, name)

        node.name = name
        node.path = new_path

        await self.change_descendants_paths(old_path, new_path)

        return node

    async def change_descendants_paths(self, old_path: str, new_path: str) -> None:
        """Change the path of all descendants"""
        descendants = await self.node_repository.get_descendants(old_path)

        for descendant in descendants:
            descendant.node.path = descendant.node.path.replace(old_path, new_path, 1)

    async def create_node(self, node: Node) -> Node:

        # validate node type with parent
        parent_node: Node | None = None
        if node.parent_id:
            parent_node = await self.node_repository.get_by_id(node.parent_id)

        if not self.validate_parent_for_child(
            node.node_type, parent_node.node_type if parent_node else None
        ):
            raise ConflictError(
                f"{node.node_type} cannot be created under "
                f"{parent_node.node_type if parent_node else 'None'}"
            )

        # validate name
        validate_node_name(node.name)

        # set node path
        node.path = await self._generate_path(node)

        # create node
        node = await self.node_repository.create(node)

        return node

    async def get_by_id(self, id: UUID) -> tuple[Node, bool] | None:
        """Returns the node and has_children with the given ID, or None if it doesn't exist."""
        model = await self.node_repository.get_by_id_with_has_children(id)
        return (model.node, model.has_children) if model else None

    async def get_by_path(self, path: str) -> tuple[Node, bool] | None:
        """Returns the node and has_children with the given path, or None if it doesn't exist"""
        model = await self.node_repository.get_by_path(path)
        return (model.node, model.has_children) if model else None

    async def get_by_paths(self, paths: list[str]) -> list[NodeQueryResult]:
        """Returns the node and has_children with the given path, or None if it doesn't exist"""
        return await self.node_repository.get_by_paths(paths)

    async def get_children(self, id: UUID) -> list[tuple[Node, bool]]:
        """Returns the children of the given node."""
        models = await self.node_repository.get_children(id)
        return [(model.node, model.has_children) for model in models]

    async def update_node(
        self, node_model: Node, node_input: UpdateNodeInput, has_children: bool | None = None
    ) -> tuple[Node, bool]:
        """Updates a node, changes path of the node and it's descendants if required."""

        # update name and path if name has changed
        if node_input.name and node_model.name != node_input.name:
            await self._rename(node_model, node_input.name)

        if node_input.display_name is not UNSET:
            node_model.display_name = node_input.display_name or node_model.name

        if node_input.description is not UNSET:
            node_model.description = node_input.description

        if node_input.sort_order is not UNSET and node_input.sort_order is not None:
            node_model.sort_order = node_input.sort_order

        node_model = await self.node_repository.update(node_model)

        if has_children is None:
            has_children = await self.node_repository.has_children(node_model.id)

        return (node_model, has_children)

    async def delete(self, node: Node) -> None:
        """Deletes a node"""

        if node.node_type == NodeType.MEDIA:
            # delete the cloudinary asset
            media = await self.media_repository.get_by_node_id(node.id)
            if media is None:
                raise NotFoundError("Media not found", field="Media")

            result = await asyncio.to_thread(
                uploader.destroy,
                media.public_id,
                invalidate=True,
            )
            if result.get("result") not in {"ok", "not found"}:
                raise ConflictError(
                    "Cloudinary asset could not be deleted: "
                    f"{result.get('result', 'unknown error')}"
                )

        await self.node_repository.delete(node)

    async def delete_all(self, nodes: list[Node]) -> None:
        """Delete a group of nodes"""

        await self.node_repository.delete_all(nodes)

    async def move(self, node: Node, parent: Node) -> Node:
        """Moves a node under a different parent."""

        if node.parent is None:
            raise ConflictError("Cannot move root node.")

        if node.parent_id == parent.id:
            return node

        if await self.node_repository.has_sibling_with_name(node, node.name, parent.id):
            raise ConflictError("Duplicate name under same parent cannot be resolved.")

        if parent.path.startswith(node.path + "/"):
            raise ConflictError("Cannot move a node into its own descendant.")

        if not self.validate_parent_for_child(node.node_type, parent.node_type):
            raise ConflictError(f"{node.node_type} cannot be created under {parent.node_type}")

        old_path = node.path
        new_path = posixpath.join(parent.path, node.name)

        node.parent_id = parent.id
        node.path = new_path

        await self.change_descendants_paths(old_path, new_path)

        return node

    async def has_children(self, id: UUID) -> bool:
        return await self.node_repository.has_children(id)

    async def determine_name(self, name: str, parent_id: UUID) -> str:
        """
        If a name is unavailable, prefix it with `copy-of`.
        If that's also unavailable then starts adding suffix from 1 to 20, before raising an Error.
        Example for `author`: `copy-of-author`, then `copy-of-author-1` through
        `copy-of-author-20`.
        """
        if await self.node_repository.is_name_available(parent_id, name):
            return name

        i = 0
        while True:
            if i >= 20:
                raise ConflictError("Please rename few items under the parent before copying.")
            new_name = f"copy-of-{name}"
            if i != 0:
                new_name += f"-{i}"
            if await self.node_repository.is_name_available(parent_id, new_name):
                return new_name
            i += 1

    def validate_parent_for_child(self, child_type: NodeType, parent_type: NodeType | None) -> bool:
        if parent_type is None and child_type != NodeType.FOLDER:
            return False

        allowed_parents = self.ALLOWED_PARENT_TYPES.get(child_type, None)

        if allowed_parents is None:
            return True

        return parent_type in allowed_parents

    async def get_all_field_types(self):
        return await self.field_type_repository.get_all()

    async def validate_rendering_name(self, name: str) -> None:
        # validate component name
        validate_rendering_name(name)
        if not await self.rendering_repository.is_component_name_available(name):
            raise ConflictError(f"{name} is already taken, please use other name")

    async def validate_placeholder_key(self, key: str) -> None:
        # validate placeholder key
        validate_node_name(key)
        if not await self.placeholder_repository.is_key_available(key):
            raise ConflictError(f"{key} is already taken, please use unique key")

    async def get_ancestor_site(self, item_node_id: UUID) -> Site | None:
        return await self.node_repository.get_ancestor_site(item_node_id)
