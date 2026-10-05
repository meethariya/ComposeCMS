from collections.abc import AsyncIterator, Awaitable, Callable
from dataclasses import dataclass
from uuid import UUID, uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.field_types.base import NodeType
from app.features.items.graphql import ItemInput, ItemType
from app.features.layout.graphql import CreateLayoutInput, LayoutType, UpdateLayoutInput
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType
from app.features.placeholder.graphql import CreatePlaceholderInput, PlaceholderType
from app.features.placement.graphql import (
    CreatePlacementInput,
    PlacementOrder,
    PlacementType,
)
from app.features.rendering.graphql import CreateRenderingInput, RenderingType
from app.features.templates.graphql import TemplateType, UpdateTemplateInput
from app.graphql.services import ServiceFactory

ItemFactory = Callable[..., Awaitable[ItemType]]
PlacementFactory = Callable[..., Awaitable[PlacementType]]


@pytest.fixture
def component_name() -> Callable[[], str]:
    def create() -> str:
        suffix = uuid4().hex.translate(str.maketrans("0123456789", "abcdefghij"))
        return f"test_component_{suffix}"

    return create


@dataclass
class PlacementContext:
    item: ItemType
    template: TemplateType
    rendering: RenderingType
    placeholder: PlaceholderType
    layout: LayoutType


@pytest.fixture
async def placement_workspace(
    db_session: AsyncSession,
    services: ServiceFactory,
) -> AsyncIterator[NodeTypeType]:
    roots = [
        node for node in await services.nodes.node_repository.get_all() if node.parent_id is None
    ]
    root = (
        roots[0]
        if roots
        else await services.nodes.create(
            CreateNodeInput(name=f"test-root-{uuid4().hex}", node_type=NodeType.FOLDER)
        )
    )
    root_created = not roots
    workspace = await services.nodes.create(
        CreateNodeInput(
            name=f"test-workspace-{uuid4().hex}",
            parent_id=root.id,
            node_type=NodeType.FOLDER,
        )
    )
    try:
        yield workspace
    finally:
        await db_session.rollback()
        await services.nodes.delete(workspace.id)
        if root_created:
            await services.nodes.delete(root.id)


@pytest.fixture
async def placement_context(
    services: ServiceFactory,
    placement_workspace: NodeTypeType,
    component_name: Callable[[], str],
) -> PlacementContext:
    suffix = uuid4().hex
    placeholder = await services.placeholder.create(
        CreatePlaceholderInput(
            node=CreateNodeInput(
                name=f"placeholder-{suffix}",
                parent_id=placement_workspace.id,
                node_type=NodeType.PLACEHOLDER,
            ),
            key=f"placeholder_{suffix}",
        )
    )
    layout = await services.layout.create(
        CreateLayoutInput(
            node=CreateNodeInput(
                name=f"layout-{suffix}",
                parent_id=placement_workspace.id,
                node_type=NodeType.LAYOUT,
            )
        )
    )
    await services.layout.update(
        layout.node_id,
        UpdateLayoutInput(placeholder_ids=[placeholder.id]),
    )
    template = await services.templates.create(
        CreateNodeInput(
            name=f"template-{suffix}",
            parent_id=placement_workspace.id,
            node_type=NodeType.TEMPLATE,
        )
    )
    await services.templates.update(template.id, UpdateTemplateInput(layout_id=layout.id))
    item = await services.items.create(
        ItemInput(
            node=CreateNodeInput(
                name=f"item-{suffix}",
                parent_id=placement_workspace.id,
                node_type=NodeType.ITEM,
            ),
            template_id=template.id,
        )
    )
    rendering = await services.rendering.create(
        CreateRenderingInput(
            node=CreateNodeInput(
                name=f"rendering-{suffix}",
                parent_id=placement_workspace.id,
                node_type=NodeType.RENDERING,
            ),
            component_name=component_name(),
        )
    )
    return PlacementContext(item, template, rendering, placeholder, layout)


@pytest.fixture
def create_item(
    services: ServiceFactory,
    placement_workspace: NodeTypeType,
) -> ItemFactory:
    async def create(template_id: UUID) -> ItemType:
        return await services.items.create(
            ItemInput(
                node=CreateNodeInput(
                    name=f"item-{uuid4().hex}",
                    parent_id=placement_workspace.id,
                    node_type=NodeType.ITEM,
                ),
                template_id=template_id,
            )
        )

    return create


@pytest.fixture
def create_placement(services: ServiceFactory) -> PlacementFactory:
    async def create(
        item_id: UUID,
        rendering_id: UUID,
        placeholder_key: str,
        order: PlacementOrder,
        *,
        datasource_id: UUID | None = None,
    ) -> PlacementType:
        return await services.placements.create(
            CreatePlacementInput(
                item_id=item_id,
                rendering_id=rendering_id,
                placeholder_key=placeholder_key,
                datasource_id=datasource_id,
                order=order,
            )
        )

    return create
