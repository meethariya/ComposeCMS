from collections.abc import AsyncIterator
from string import ascii_lowercase
from uuid import uuid4

import pytest
from sqlalchemy import delete

from app.core.field_types.base import NodeType
from app.db.database import EdgeAsyncSessionLocal
from app.features.edge.models import PublishedItem
from app.features.items.graphql import ItemInput
from app.features.language.graphql import CreateLanguageInput, CreateLocaleInput
from app.features.nodes.graphql import CreateNodeInput
from app.features.publisher.models import PublishJob
from app.features.site.graphql import CreateSiteInput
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
async def publisher_page_folder(services: ServiceFactory, publisher_workspace):
    workspace, _, _ = publisher_workspace
    code = "".join(ascii_lowercase[index] for index in (uuid4().int % 26, uuid4().int % 26))
    language = await services.language.create(
        CreateLanguageInput(
            name=f"pub-lang-{uuid4().hex[:8]}",
            native_name=f"pub-native-{uuid4().hex[:8]}",
            code=code,
        )
    )
    locale = await services.locale.create(
        CreateLocaleInput(
            language_id=language.id,
            code=f"pub-{uuid4().hex[:12]}",
            name=f"pub-locale-{uuid4().hex[:8]}",
        )
    )
    site = await services.site.create(
        CreateSiteInput(
            node=CreateNodeInput(
                name=f"site-{uuid4().hex}",
                parent_id=workspace.id,
                node_type=NodeType.SITE,
            ),
            default_locale_id=locale.id,
            domain=f"https://site-{uuid4().hex}.example.com",
        )
    )
    folder = await services.nodes.create(
        CreateNodeInput(
            name=f"page-folder-{uuid4().hex}",
            parent_id=site.node_id,
            node_type=NodeType.FOLDER,
        )
    )

    try:
        yield folder
    finally:
        await services.site.delete(site.id)
        await services.locale.delete(locale.id)
        await services.language.delete(language.id)


@pytest.fixture
async def running_app() -> AsyncIterator[None]:
    async with lifespan(app):
        yield
