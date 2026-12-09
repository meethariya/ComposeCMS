from collections.abc import AsyncIterator, Awaitable, Callable
from string import ascii_lowercase
from uuid import UUID, uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.field_types.base import NodeType
from app.features.language.graphql import CreateLanguageInput, CreateLocaleInput, LocaleType
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType
from app.features.site.graphql import CreateSiteInput, SiteType
from app.graphql.services import ServiceFactory

SiteFactory = Callable[[UUID], Awaitable[SiteType]]


@pytest.fixture
async def site_test_data(
    db_session: AsyncSession, services: ServiceFactory
) -> AsyncIterator[tuple[NodeTypeType, LocaleType]]:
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

    code = "".join(ascii_lowercase[index] for index in (uuid4().int % 26, uuid4().int % 26))
    language = await services.language.create(
        CreateLanguageInput(
            name=f"Test language {uuid4().hex}",
            native_name=f"Native language {uuid4().hex}",
            code=code,
        )
    )
    locale = await services.locale.create(
        CreateLocaleInput(
            language_id=language.id,
            code=f"s-{uuid4().hex}",
            name=f"Test locale {uuid4().hex}",
        )
    )

    try:
        yield workspace, locale
    finally:
        await db_session.rollback()
        await services.nodes.delete(workspace.id)
        if root_created:
            await services.nodes.delete(root.id)
        await services.locale.delete(locale.id)
        await services.language.delete(language.id)
        await db_session.commit()


@pytest.fixture
def create_site(services: ServiceFactory, site_test_data) -> SiteFactory:
    async def create(parent_id: UUID) -> SiteType:
        _, locale = site_test_data
        return await services.site.create(
            CreateSiteInput(
                node=CreateNodeInput(
                    name=f"site-{uuid4().hex}",
                    parent_id=parent_id,
                ),
                default_locale_id=locale.id,
                domain=f"https://site-{uuid4().hex}.example.com",
            )
        )

    return create
