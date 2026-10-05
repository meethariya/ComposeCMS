from collections.abc import AsyncIterator, Awaitable, Callable
from uuid import UUID, uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.field_types.base import NodeType
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType
from app.features.templates.graphql import TemplateType
from app.graphql.services import ServiceFactory


@pytest.fixture
async def template_workspace(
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
) -> Callable[[UUID], Awaitable[TemplateType]]:
    async def create(parent_id: UUID) -> TemplateType:
        return await services.templates.create(
            CreateNodeInput(name=f"template-{uuid4().hex}", parent_id=parent_id)
        )

    return create
