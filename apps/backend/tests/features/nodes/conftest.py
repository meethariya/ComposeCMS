from collections.abc import AsyncIterator, Awaitable, Callable
from uuid import UUID, uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.field_types.base import NodeType
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType
from app.graphql.services import ServiceFactory


@pytest.fixture
async def node_workspace(
    db_session: AsyncSession,
    services: ServiceFactory,
) -> AsyncIterator[NodeTypeType]:
    root_created = False
    root_id: UUID | None = None
    workspace_id: UUID | None = None

    try:
        roots = [
            node
            for node in await services.nodes.node_repository.get_all()
            if node.parent_id is None
        ]
        root_created = not roots
        if roots:
            root_id = roots[0].id
        else:
            root = await services.nodes.create(
                CreateNodeInput(name=f"test-root-{uuid4().hex}", node_type=NodeType.FOLDER)
            )
            root_id = root.id

        workspace = await services.nodes.create(
            CreateNodeInput(
                name=f"test-workspace-{uuid4().hex}",
                parent_id=root_id,
                node_type=NodeType.FOLDER,
            )
        )
        workspace_id = workspace.id
        yield workspace
    finally:
        await db_session.rollback()
        if workspace_id is not None:
            await services.nodes.delete(workspace_id)
        if root_created and root_id is not None:
            await services.nodes.delete(root_id)


@pytest.fixture
def create_folder(
    services: ServiceFactory,
) -> Callable[[UUID], Awaitable[NodeTypeType]]:
    async def create(parent_id: UUID) -> NodeTypeType:
        return await services.nodes.create(
            CreateNodeInput(
                name=f"test-folder-{uuid4().hex}",
                parent_id=parent_id,
                node_type=NodeType.FOLDER,
            )
        )

    return create
