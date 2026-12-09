from typing import TYPE_CHECKING, override
from uuid import UUID

from sqlalchemy.orm import selectinload

from app.core.CopyableService import CopyableService, CopyContext
from app.core.exceptions import ConflictError, NotFoundError
from app.core.field_types.base import NodeType
from app.features.language.models import Locale
from app.features.language.repository import LocaleRepository
from app.features.layout.models import Layout
from app.features.placeholder.models import Placeholder
from app.features.rendering.models import Rendering
from app.features.site.models import Site
from app.features.site.repository import SiteRepository
from app.features.templates.models import Template, TemplateField

from .graphql import CreateNodeInput, NodeTypeType, UpdateNodeInput
from .mapper import create_input_to_model, model_to_schema
from .models import Node
from .repository import NodeRepository
from .util import NodeUtil

if TYPE_CHECKING:
    from .models import Node


class NodeService(CopyableService):
    node_types = frozenset({NodeType.FOLDER})

    def __init__(
        self,
        node_repository: NodeRepository,
        node_util: NodeUtil,
        locale_repository: LocaleRepository,
        site_repository: SiteRepository,
    ):
        self.node_repository = node_repository
        self.node_util = node_util
        self.locale_repository = locale_repository
        self.site_repository = site_repository

    async def _get_default_site_locale(self) -> Locale:
        locale = await self.locale_repository.get_by_code("en-en")
        if locale is not None:
            return locale

        locales = await self.locale_repository.get_all()
        if not locales:
            raise ConflictError("No locales present.")
        return locales[0]

    async def create(self, node: CreateNodeInput) -> NodeTypeType:
        """Creates a node in the content tree."""

        node_model = create_input_to_model(node)
        if node_model.node_type == NodeType.SITE:
            domain = f"https://{node_model.name}.com"
            if await self.site_repository.get_by_domain(domain) is not None:
                raise ConflictError("Domain is already in use.", field="Domain")

        node_model = await self.node_util.create_node(node_model)

        # create object based on node_type
        other_obj: Template | TemplateField | Rendering | Placeholder | Layout | Site | None = None
        if node_model.node_type == NodeType.SITE:
            site_locale = await self._get_default_site_locale()
            other_obj = Site(
                node=node_model,
                default_locale=site_locale,
                domain=f"https://{node_model.name}.com",
            )
        elif node_model.node_type == NodeType.TEMPLATE:
            other_obj = Template(node=node_model)
        elif node_model.node_type == NodeType.TEMPLATE_FIELD:
            all_field_types = await self.node_util.get_all_field_types()
            if len(all_field_types) == 0:
                raise ConflictError("No field type available")
            default_field_type_id = all_field_types[0].id
            other_obj = TemplateField(
                field_type_id=default_field_type_id,
                node=node_model,
                source=None,
                default_value=None,
                is_shared=None,
                is_unversioned=None,
                is_required=None,
                regex=None,
                max_length=None,
                min_length=None,
                max_value=None,
                min_value=None,
            )
        elif node_model.node_type == NodeType.RENDERING:
            component_name = node_model.name.replace("-", "_").strip()
            await self.node_util.validate_rendering_name(component_name)
            other_obj = Rendering(node=node_model, component_name=component_name)
        elif node_model.node_type == NodeType.PLACEHOLDER:
            await self.node_util.validate_placeholder_key(node_model.name)
            other_obj = Placeholder(
                node=node_model,
                key=node_model.name,
            )
        elif node_model.node_type == NodeType.LAYOUT:
            other_obj = Layout(
                node=node_model,
            )
        if other_obj is not None:
            self.node_repository.db.add(other_obj)

        await self.node_repository.db.commit()
        return model_to_schema(node_model)

    async def get_by_id(self, id: UUID) -> NodeTypeType | None:
        """Returns the node with the given ID, or None if it doesn't exist."""
        model = await self.node_repository.get_by_id_with_has_children(id)
        return model_to_schema(model.node, model.has_children) if model else None

    async def get_all_by_ids(self, ids: list[UUID]) -> list[NodeTypeType]:
        """Returns the node with the given ID, or None if it doesn't exist."""
        result = await self.node_repository.get_all_by_ids(ids)
        return [model_to_schema(model.node, model.has_children) for model in result]

    async def get_all_by_paths(self, paths: list[str]) -> list[NodeTypeType]:
        """Returns the node with the given ID, or None if it doesn't exist."""
        result = await self.node_repository.get_all_by_paths(paths)
        return [model_to_schema(model.node, model.has_children) for model in result]

    async def get_by_path(self, path: str) -> NodeTypeType | None:
        """Returns the node with the given path, or None if it doesn't exist"""
        model = await self.node_repository.get_by_path(path)
        return model_to_schema(model.node, model.has_children) if model else None

    async def get_children(self, id: UUID) -> list[NodeTypeType]:
        """Returns the children of the given node."""
        models = await self.node_repository.get_children(id)
        return [model_to_schema(model.node, model.has_children) for model in models]

    async def update(self, id: UUID, input: UpdateNodeInput) -> NodeTypeType | None:
        """Updates a node"""
        model = await self.node_repository.get_by_id_with_has_children(id)

        if not model:
            return None

        node_model, has_children = await self.node_util.update_node(
            model.node, input, model.has_children
        )

        await self.node_repository.db.commit()
        return model_to_schema(node_model, has_children)

    async def delete(self, id: UUID) -> bool:
        """Deletes an node and its fields."""
        node = await self.node_repository.get_by_id(id)

        if not node:
            return False

        await self.node_util.delete(node)
        await self.node_repository.db.commit()
        return True

    async def move(self, node_id: UUID, parent_id: UUID) -> NodeTypeType:
        if node_id == parent_id:
            raise ConflictError("Invalid move operation.")

        node = await self.node_repository.get_by_id(node_id, selectinload(Node.parent))
        parent = await self.node_repository.get_by_id(parent_id)

        if node is None:
            raise NotFoundError("Node not found.", field="Node")
        if parent is None:
            raise NotFoundError("Parent not found.", field="Parent")

        node = await self.node_util.move(node, parent)

        await self.node_repository.db.commit()
        await self.node_repository.db.refresh(node)

        return model_to_schema(node)

    @override
    async def copy(self, context: CopyContext) -> None:
        """Copy a folder"""
        pass
