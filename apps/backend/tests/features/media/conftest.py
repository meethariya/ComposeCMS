from collections.abc import AsyncIterator, Awaitable, Callable
from uuid import UUID, uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.field_types.base import NodeType
from app.features.media.graphql import CreateMediaInput, MediaType
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType
from app.graphql.services import ServiceFactory


@pytest.fixture
async def media_workspace(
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
def create_media(
    services: ServiceFactory,
) -> Callable[[UUID], Awaitable[MediaType]]:
    async def create(parent_id: UUID) -> MediaType:
        return await services.media.create_media(
            CreateMediaInput(
                node=CreateNodeInput(
                    name=f"media-{uuid4().hex}",
                    parent_id=parent_id,
                    node_type=NodeType.MEDIA,
                ),
                asset_id=f"asset-{uuid4().hex}",
                public_id=f"public-{uuid4().hex}",
                secure_url="https://res.cloudinary.com/test/image/upload/example.jpg",
                version=123,
                height=1080,
                width=1920,
            )
        )

    return create
