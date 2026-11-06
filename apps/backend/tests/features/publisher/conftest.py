from collections.abc import AsyncIterator
from uuid import uuid4

import pytest
from sqlalchemy import delete

from app.core.field_types.base import NodeType
from app.db.database import EdgeAsyncSessionLocal
from app.features.edge.models import PublishedItem
from app.features.items.graphql import CreateNodeInput, ItemInput
from app.features.publisher.models import PublishJob
from app.graphql.services import ServiceFactory
from app.main import app, lifespan


@pytest.fixture
async def publisher_workspace(db_session):
    services = ServiceFactory(db_session)
    roots = [
        node for node in await services.nodes.node_repository.get_all() if node.parent_id is None
    ]
    root_created = False
    root = roots[0] if roots else None
    if root is None:
        root = await services.nodes.create(
            CreateNodeInput(name=f"test-root-{uuid4().hex}", node_type=NodeType.FOLDER)
        )
        root_created = True

    workspace = await services.nodes.create(
        CreateNodeInput(
            name=f"test-publisher-{uuid4().hex}",
            parent_id=root.id,
            node_type=NodeType.FOLDER,
        )
    )
    template = await services.templates.create(
        CreateNodeInput(name=f"template-{uuid4().hex}", parent_id=workspace.id)
    )
    item = await services.items.create(
        ItemInput(
            node=CreateNodeInput(
                name=f"item-{uuid4().hex}",
                parent_id=workspace.id,
                node_type=NodeType.ITEM,
            ),
            template_id=template.id,
        )
    )

    yield workspace, template, item

    from app.db.database import AsyncSessionLocal

    async with AsyncSessionLocal() as cleanup:
        await cleanup.execute(delete(PublishJob).where(PublishJob.item_id == item.id))
        await cleanup.commit()
        await services.nodes.delete(workspace.id)
        await cleanup.commit()
        if root_created:
            await services.nodes.delete(root.id)

    async with EdgeAsyncSessionLocal() as cleanup:
        await cleanup.execute(delete(PublishedItem).where(PublishedItem.item_id == item.id))
        await cleanup.commit()


@pytest.fixture
async def running_app() -> AsyncIterator[None]:
    async with lifespan(app):
        yield
