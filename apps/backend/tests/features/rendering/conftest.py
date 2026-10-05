from collections.abc import AsyncIterator, Awaitable, Callable
from uuid import UUID, uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.field_types.base import NodeType
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType
from app.features.placeholder.graphql import CreatePlaceholderInput, PlaceholderType
from app.features.rendering.graphql import CreateRenderingInput, RenderingType
from app.features.templates.graphql import TemplateType
from app.graphql.services import ServiceFactory

RenderingFactory = Callable[[UUID], Awaitable[RenderingType]]
TemplateFactory = Callable[[UUID], Awaitable[TemplateType]]
PlaceholderFactory = Callable[[UUID], Awaitable[PlaceholderType]]


def _component_name(prefix: str = "test_component") -> str:
    suffix = uuid4().hex.translate(str.maketrans("0123456789", "abcdefghij"))
    return f"{prefix}_{suffix}"


@pytest.fixture
def component_name() -> Callable[..., str]:
    return _component_name


@pytest.fixture
async def rendering_workspace(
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
def create_rendering(
    services: ServiceFactory,
    component_name: Callable[..., str],
) -> RenderingFactory:
    async def create(parent_id: UUID) -> RenderingType:
        return await services.rendering.create(
            CreateRenderingInput(
                node=CreateNodeInput(
                    name=f"rendering-{uuid4().hex}",
                    parent_id=parent_id,
                    node_type=NodeType.RENDERING,
                ),
                component_name=component_name(),
            )
        )

    return create


@pytest.fixture
def create_placeholder(services: ServiceFactory) -> PlaceholderFactory:
    async def create(parent_id: UUID) -> PlaceholderType:
        return await services.placeholder.create(
            CreatePlaceholderInput(
                node=CreateNodeInput(
                    name=f"placeholder-{uuid4().hex}",
                    parent_id=parent_id,
                    node_type=NodeType.PLACEHOLDER,
                ),
                key=f"placeholder_key_{uuid4().hex}",
            )
        )

    return create


@pytest.fixture
def create_template(services: ServiceFactory) -> TemplateFactory:
    async def create(parent_id: UUID) -> TemplateType:
        return await services.templates.create(
            CreateNodeInput(name=f"template-{uuid4().hex}", parent_id=parent_id)
        )

    return create
