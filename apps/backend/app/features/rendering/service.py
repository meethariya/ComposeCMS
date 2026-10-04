from typing import TYPE_CHECKING, override
from uuid import UUID

from sqlalchemy.orm import selectinload
from strawberry import UNSET

from app.core.CopyableService import CopyableService, CopyContext
from app.core.exceptions import ConflictError, NotFoundError
from app.core.field_types.base import NodeType
from app.features.nodes.mapper import create_input_to_model
from app.features.placeholder.graphql import PlaceholderType
from app.features.placeholder.mapper import placeholder_model_to_type

from .mapper import rendering_model_to_type
from .models import Rendering

if TYPE_CHECKING:
    from app.features.nodes.util import NodeUtil
    from app.features.placeholder.repository import PlaceholderRepository
    from app.features.templates.util import TemplateUtil

    from .graphql import CreateRenderingInput, RenderingType, UpdateRenderingInput
    from .repository import RenderingRepository


class RenderingService(CopyableService):
    node_types = frozenset({NodeType.RENDERING})

    def __init__(
        self,
        node_util: NodeUtil,
        template_util: TemplateUtil,
        rendering_repository: RenderingRepository,
        placeholder_repository: PlaceholderRepository,
    ):
        self.node_util = node_util
        self.template_util = template_util
        self.rendering_repository = rendering_repository
        self.placeholder_repository = placeholder_repository

    async def create(self, input: CreateRenderingInput) -> RenderingType:

        await self.node_util.validate_rendering_name(input.component_name)

        # create the node
        node_model = create_input_to_model(input.node)
        node_model.node_type = NodeType.RENDERING
        node = await self.node_util.create_node(node_model)

        rendering_model = Rendering(
            node=node,
            node_id=node.id,
            component_name=input.component_name,
        )

        if input.datasource_template_id is not None and input.datasource_template_id is not UNSET:
            template = await self.template_util.get_template_by_id(input.datasource_template_id)
            if template is None:
                template = await self.template_util.get_template_by_node_id(
                    input.datasource_template_id
                )  # throws error if not found
                template = template[0]
            rendering_model.datasource_template_id = input.datasource_template_id

        if input.parameters_template_id is not None and input.parameters_template_id is not UNSET:
            template = await self.template_util.get_template_by_id(input.parameters_template_id)
            if template is None:
                template = await self.template_util.get_template_by_node_id(
                    input.parameters_template_id
                )  # throws error if not found
                template = template[0]
            rendering_model.parameters_template_id = input.parameters_template_id

        rendering_model = await self.rendering_repository.create(rendering_model)

        await self.rendering_repository.db.commit()

        return rendering_model_to_type(rendering_model)

    async def get_by_id(self, id: UUID) -> RenderingType | None:
        rendering = await self.rendering_repository.get_by_id(id)

        if not rendering:
            return None

        return rendering_model_to_type(rendering)

    async def get_by_node_id(self, node_id: UUID) -> RenderingType | None:
        rendering = await self.rendering_repository.get_by_node_id(node_id)
        if rendering is None:
            return None
        return rendering_model_to_type(rendering)

    async def get_by_path(self, path: str) -> RenderingType | None:

        node_model = await self.node_util.get_by_path(path)
        if not node_model:
            raise NotFoundError("Node not found", field="Node")
        node = node_model[0]

        rendering = await self.rendering_repository.get_by_node_id(node.id)
        if rendering is None:
            return None

        return rendering_model_to_type(rendering)

    async def get_by_ids(self, ids: list[UUID]) -> list[RenderingType]:
        renderings = await self.rendering_repository.get_by_ids(ids)

        return [rendering_model_to_type(rendering) for rendering in renderings]

    async def get_by_node_ids(self, node_ids: list[UUID]) -> list[RenderingType]:
        renderings = await self.rendering_repository.get_by_node_ids(node_ids)

        return [rendering_model_to_type(rendering) for rendering in renderings]

    async def get_by_paths(self, paths: list[str]) -> list[RenderingType]:
        node_models = await self.node_util.get_by_paths(paths)
        node_ids = list(map(lambda n: n.node.id, node_models))

        renderings = await self.rendering_repository.get_by_node_ids(node_ids)

        return [rendering_model_to_type(rendering) for rendering in renderings]

    async def get_by_component_name(self, component_name: str) -> RenderingType | None:
        rendering = await self.rendering_repository.get_by_component_name(component_name)
        if rendering is None:
            return None
        return rendering_model_to_type(rendering)

    async def get_placeholders(self, rendering_id: UUID) -> "list[PlaceholderType]":
        rendering = await self.rendering_repository.get_by_id(
            rendering_id, selectinload(Rendering.placeholders)
        )

        if not rendering:
            return []

        return [placeholder_model_to_type(placeholder) for placeholder in rendering.placeholders]

    async def update(
        self, rendering_node_id: UUID, input: UpdateRenderingInput
    ) -> RenderingType | None:
        rendering = await self.rendering_repository.get_by_node_id(rendering_node_id)
        if rendering is None:
            raise NotFoundError("Rendering not found", field="Rendering")

        if input.node:
            node = await self.node_util.update_node(rendering.node, input.node)
            rendering.node = node[0]

        if input.component_name:
            await self.node_util.validate_rendering_name(input.component_name)
            rendering.component_name = input.component_name

        if input.datasource_template_id is not UNSET:
            if input.datasource_template_id is None:
                rendering.datasource_template_id = None
                rendering.datasource_template = None
            else:
                template = await self.template_util.get_template_by_id(input.datasource_template_id)
                if template is None:
                    template = await self.template_util.get_template_by_node_id(
                        input.datasource_template_id
                    )
                    template = template[0]

                rendering.datasource_template_id = input.datasource_template_id
                rendering.datasource_template = template

        if input.parameters_template_id is not UNSET:
            if input.parameters_template_id is None:
                rendering.parameters_template_id = None
                rendering.parameters_template = None
            else:
                template = await self.template_util.get_template_by_id(input.parameters_template_id)
                if template is None:
                    template = await self.template_util.get_template_by_node_id(
                        input.parameters_template_id
                    )
                    template = template[0]

                rendering.parameters_template_id = input.parameters_template_id
                rendering.parameters_template = template

        if input.placeholder_ids is not UNSET:
            placeholder_ids = input.placeholder_ids
            if placeholder_ids is not None and len(placeholder_ids) != 0:
                placeholders = await self.placeholder_repository.get_by_ids(placeholder_ids)
                if len(placeholders) == 0:
                    placeholders = await self.placeholder_repository.get_by_node_ids(
                        placeholder_ids
                    )
                    placeholder_ids = list(map(lambda p: p.id, placeholders))

                if len(placeholder_ids) != len(placeholders):
                    raise NotFoundError("Invalid placeholder IDs provided.", field="Placeholders")

            await self.rendering_repository.replace_placeholders(
                rendering.id, placeholder_ids if placeholder_ids is not None else []
            )

        rendering = await self.rendering_repository.update(rendering)

        await self.rendering_repository.db.commit()

        return rendering_model_to_type(rendering)

    async def delete(self, id: UUID) -> bool:
        rendering = await self.rendering_repository.get_by_id(id)

        if not rendering:
            return False

        await self.node_util.delete(rendering.node)

        await self.rendering_repository.db.commit()
        return True

    @override
    async def copy(self, context: CopyContext) -> None:
        """Copy a rendering node"""

        # ensure the parent is a Folder only.
        parent_node = await self.node_util.get_by_id(context.parent_node_id)
        if not parent_node or parent_node[0].node_type != NodeType.FOLDER:
            raise ConflictError("Can copy a rendering inside folder only.")

        rendering_model = await self.rendering_repository.get_by_node_id(
            context.original_node_id, selectinload(Rendering.placeholders)
        )

        if not rendering_model:
            raise NotFoundError("Rendering not found", field="Rendering")

        # create new Rendering object
        new_rendering = self.node_util.clone_model_instance(
            rendering_model, set(["id", "created_at", "updated_at", "node_id", "component_name"])
        )

        # update new node details
        new_rendering.node_id = context.new_node.id

        # update component name
        new_rendering.component_name = rendering_model.component_name + "Copied"

        # save in DB to get UUID.
        await self.rendering_repository.create(new_rendering)

        # add new records for placeholders
        rendering_placeholder_ids = list(map(lambda p: p.id, rendering_model.placeholders))
        await self.rendering_repository.replace_placeholders(
            new_rendering.id, rendering_placeholder_ids
        )
