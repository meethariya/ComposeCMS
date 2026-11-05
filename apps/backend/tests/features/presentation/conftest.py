import random
import string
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
    PlacementPosition,
    PlacementType,
)
from app.features.rendering.graphql import (
    CreateRenderingInput,
    RenderingType,
    UpdateRenderingInput,
)
from app.features.templates.graphql import TemplateType, UpdateTemplateInput
from app.graphql.services import ServiceFactory

ItemFactory = Callable[[UUID], Awaitable[ItemType]]
TemplateFactory = Callable[[], Awaitable[TemplateType]]
PlaceholderFactory = Callable[[str], Awaitable[PlaceholderType]]
RenderingFactory = Callable[..., Awaitable[RenderingType]]
PlacementFactory = Callable[..., Awaitable[PlacementType]]


def generate_letter_string(length):
    # Contains 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
    letters = string.ascii_letters

    return "".join(random.choices(letters, k=length))


@dataclass
class PresentationContext:
    item: ItemType
    template: TemplateType
    layout: LayoutType
    placeholder: PlaceholderType
    rendering: RenderingType


@pytest.fixture
async def presentation_workspace(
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
def create_template(
    services: ServiceFactory,
    presentation_workspace: NodeTypeType,
) -> TemplateFactory:
    async def create() -> TemplateType:
        return await services.templates.create(
            CreateNodeInput(
                name=f"template-{uuid4().hex}",
                parent_id=presentation_workspace.id,
                node_type=NodeType.TEMPLATE,
            )
        )

    return create


@pytest.fixture
def create_item(
    services: ServiceFactory,
    presentation_workspace: NodeTypeType,
) -> ItemFactory:
    async def create(template_id: UUID) -> ItemType:
        return await services.items.create(
            ItemInput(
                node=CreateNodeInput(
                    name=f"item-{uuid4().hex}",
                    parent_id=presentation_workspace.id,
                    node_type=NodeType.ITEM,
                ),
                template_id=template_id,
            )
        )

    return create


@pytest.fixture
def create_placeholder(
    services: ServiceFactory,
    presentation_workspace: NodeTypeType,
) -> PlaceholderFactory:
    async def create(key: str) -> PlaceholderType:
        return await services.placeholder.create(
            CreatePlaceholderInput(
                node=CreateNodeInput(
                    name=f"placeholder-{uuid4().hex}",
                    parent_id=presentation_workspace.id,
                    node_type=NodeType.PLACEHOLDER,
                ),
                key=key,
            )
        )

    return create


@pytest.fixture
def create_layout(
    services: ServiceFactory,
    presentation_workspace: NodeTypeType,
) -> Callable[..., Awaitable[LayoutType]]:
    async def create(placeholders: list[PlaceholderType] | None = None) -> LayoutType:
        layout = await services.layout.create(
            CreateLayoutInput(
                node=CreateNodeInput(
                    name=f"layout-{uuid4().hex}",
                    parent_id=presentation_workspace.id,
                    node_type=NodeType.LAYOUT,
                )
            )
        )
        if placeholders is not None:
            await services.layout.update(
                layout.node_id,
                UpdateLayoutInput(placeholder_ids=[placeholder.id for placeholder in placeholders]),
            )
        return layout

    return create


@pytest.fixture
def create_rendering(
    services: ServiceFactory,
    presentation_workspace: NodeTypeType,
) -> RenderingFactory:
    async def create(
        *,
        datasource_template_id: UUID | None = None,
        placeholders: list[PlaceholderType] | None = None,
    ) -> RenderingType:
        rendering = await services.rendering.create(
            CreateRenderingInput(
                node=CreateNodeInput(
                    name=f"rendering-{uuid4().hex}",
                    parent_id=presentation_workspace.id,
                    node_type=NodeType.RENDERING,
                ),
                component_name=f"test_component_{generate_letter_string(5)}",
                datasource_template_id=datasource_template_id,
            )
        )
        if placeholders is not None:
            await services.rendering.update(
                rendering.node_id,
                UpdateRenderingInput(
                    placeholder_ids=[placeholder.id for placeholder in placeholders]
                ),
            )
        return rendering

    return create


@pytest.fixture
def create_placement(services: ServiceFactory) -> PlacementFactory:
    async def create(
        item_id: UUID,
        rendering_id: UUID,
        placeholder_key: str,
        *,
        datasource_id: UUID | None = None,
    ) -> PlacementType:
        return await services.placements.create(
            CreatePlacementInput(
                item_id=item_id,
                rendering_id=rendering_id,
                placeholder_key=placeholder_key,
                datasource_id=datasource_id,
                order=PlacementOrder(position=PlacementPosition.LAST),
            )
        )

    return create


@pytest.fixture
async def presentation_context(
    create_template: TemplateFactory,
    create_item: ItemFactory,
    create_placeholder: PlaceholderFactory,
    create_layout: Callable[..., Awaitable[LayoutType]],
    create_rendering: RenderingFactory,
    services: ServiceFactory,
) -> PresentationContext:
    suffix = uuid4().hex
    placeholder = await create_placeholder(f"root_{suffix}")
    layout = await create_layout([placeholder])
    template = await create_template()
    await services.templates.update(template.id, UpdateTemplateInput(layout_id=layout.id))
    item = await create_item(template.id)
    rendering = await create_rendering()
    return PresentationContext(item, template, layout, placeholder, rendering)
