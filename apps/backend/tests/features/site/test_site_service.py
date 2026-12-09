from collections.abc import Awaitable, Callable
from uuid import UUID, uuid4

import pytest

from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.core.field_types.base import NodeType
from app.features.language.graphql import CreateLocaleInput
from app.features.nodes.graphql import CreateNodeInput, UpdateNodeInput
from app.features.site.graphql import CreateSiteInput, SiteType, UpdateSiteInput
from app.graphql.services import ServiceFactory

SiteFactory = Callable[[UUID], Awaitable[SiteType]]


class TestSiteService:
    async def test_node_service_rejects_site_creation_without_any_locale(
        self,
        services: ServiceFactory,
        site_test_data,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        workspace, _ = site_test_data

        async def no_default_locale(code: str):
            del code
            return None

        async def no_locales():
            return []

        monkeypatch.setattr(services.site.locale_repository, "get_by_code", no_default_locale)
        monkeypatch.setattr(services.site.locale_repository, "get_all", no_locales)

        with pytest.raises(ConflictError, match="No locales present\\."):
            await services.nodes.create(
                CreateNodeInput(
                    name=f"node-site-{uuid4().hex}",
                    parent_id=workspace.id,
                    node_type=NodeType.SITE,
                )
            )

    async def test_node_service_creation_persists_site_with_preferred_or_first_locale(
        self,
        services: ServiceFactory,
        site_test_data,
    ) -> None:
        workspace, _ = site_test_data
        preferred_locale = await services.locale.get_by_code("en-en")
        locales = await services.site.locale_repository.get_all()
        expected_locale = preferred_locale or locales[0]

        node = await services.nodes.create(
            CreateNodeInput(
                name=f"node-site-{uuid4().hex}",
                parent_id=workspace.id,
                node_type=NodeType.SITE,
            )
        )
        site = await services.site.get_by_node_id(node.id)

        assert site is not None
        assert site.domain == f"https://{node.name}.com"
        assert site.default_locale_id == expected_locale.id

    async def test_creates_site_and_resolves_it_by_id_node_id_and_path(
        self,
        services: ServiceFactory,
        site_test_data,
        create_site: SiteFactory,
    ) -> None:
        workspace, locale = site_test_data
        created = await create_site(workspace.id)

        assert created.node.node_type == NodeType.SITE
        assert created.domain.startswith("https://site-")
        assert created.domain.endswith(".example.com")
        assert created.default_locale_id == locale.id
        assert created.default_locale.id == locale.id
        by_id = await services.site.get_by_id(created.id)
        by_node_id = await services.site.get_by_node_id(created.node_id)
        by_path = await services.site.get_by_path(created.node.path)
        assert by_id is not None and by_id.id == created.id
        assert by_node_id is not None and by_node_id.id == created.id
        assert by_path is not None and by_path.id == created.id
        assert created.id in {site.id for site in await services.site.get_all()}

    async def test_rejects_non_folder_parent_and_unknown_locale(
        self,
        services: ServiceFactory,
        site_test_data,
        create_site: SiteFactory,
    ) -> None:
        workspace, locale = site_test_data
        existing = await create_site(workspace.id)

        with pytest.raises(ConflictError, match="cannot be created under"):
            await services.site.create(
                CreateSiteInput(
                    node=CreateNodeInput(
                        name=f"nested-{uuid4().hex}",
                        parent_id=existing.node_id,
                    ),
                    default_locale_id=locale.id,
                    domain=f"https://nested-{uuid4().hex}.example.com",
                )
            )
        with pytest.raises(NotFoundError, match="Locale not found"):
            await services.site.create(
                CreateSiteInput(
                    node=CreateNodeInput(
                        name=f"invalid-locale-{uuid4().hex}",
                        parent_id=workspace.id,
                    ),
                    default_locale_id=uuid4(),
                    domain=f"https://invalid-locale-{uuid4().hex}.example.com",
                )
            )

    async def test_updates_site_by_site_id_and_rejects_null_or_missing_locale(
        self,
        services: ServiceFactory,
        site_test_data,
        create_site: SiteFactory,
    ) -> None:
        workspace, locale = site_test_data
        site = await create_site(workspace.id)
        renamed = f"renamed-{uuid4().hex}"

        updated = await services.site.update(
            site.id,
            UpdateSiteInput(node=UpdateNodeInput(name=renamed)),
        )
        assert updated.node.name == renamed
        assert updated.domain == site.domain
        assert updated.default_locale_id == locale.id

        with pytest.raises(ValidationError, match="cannot be null"):
            await services.site.update(site.id, UpdateSiteInput(default_locale_id=None))
        with pytest.raises(ValidationError, match="Domain cannot be null"):
            await services.site.update(site.id, UpdateSiteInput(domain=None))
        with pytest.raises(NotFoundError, match="Locale not found"):
            await services.site.update(site.id, UpdateSiteInput(default_locale_id=uuid4()))
        with pytest.raises(NotFoundError, match="Site not found"):
            await services.site.update(uuid4(), UpdateSiteInput())

        updated_locale = await services.locale.create(
            CreateLocaleInput(
                language_id=locale.language_id,
                code=f"u-{uuid4().hex}",
                name=f"Updated locale {uuid4().hex}",
            )
        )
        changed_locale = await services.site.update(
            site.id,
            UpdateSiteInput(default_locale_id=updated_locale.id),
        )
        assert changed_locale.default_locale_id == updated_locale.id

        updated_domain = f"https://updated-{uuid4().hex}.example.com"
        changed_domain = await services.site.update(
            site.id,
            UpdateSiteInput(domain=updated_domain),
        )
        assert changed_domain.domain == updated_domain

    async def test_rejects_duplicate_site_domains_on_create_and_update(
        self,
        services: ServiceFactory,
        site_test_data,
        create_site: SiteFactory,
    ) -> None:
        workspace, locale = site_test_data
        site = await create_site(workspace.id)

        with pytest.raises(ConflictError, match="Domain is already in use"):
            await services.site.create(
                CreateSiteInput(
                    node=CreateNodeInput(
                        name=f"duplicate-domain-{uuid4().hex}",
                        parent_id=workspace.id,
                    ),
                    default_locale_id=locale.id,
                    domain=site.domain,
                )
            )

        other_site = await create_site(workspace.id)
        with pytest.raises(ConflictError, match="Domain is already in use"):
            await services.site.update(other_site.id, UpdateSiteInput(domain=site.domain))

    async def test_path_lookup_distinguishes_missing_node_and_non_site_node(
        self,
        services: ServiceFactory,
        site_test_data,
    ) -> None:
        workspace, _ = site_test_data

        assert await services.site.get_by_path(f"/missing-{uuid4().hex}") is None
        assert await services.site.get_by_path(workspace.path) is None

    async def test_deletes_site_and_node(
        self,
        services: ServiceFactory,
        site_test_data,
        create_site: SiteFactory,
    ) -> None:
        workspace, _ = site_test_data
        site = await create_site(workspace.id)

        assert await services.site.delete(site.id) is True
        assert await services.site.get_by_id(site.id) is None
        assert await services.nodes.get_by_id(site.node_id) is None
        assert await services.site.delete(site.id) is False

    async def test_copies_site_and_preserves_its_default_locale(
        self,
        services: ServiceFactory,
        site_test_data,
        create_site: SiteFactory,
    ) -> None:
        workspace, locale = site_test_data
        source = await create_site(workspace.id)

        copied_node = await services.copy.copy(source.node_id, workspace.id)
        copied = await services.site.get_by_node_id(copied_node.id)

        assert copied is not None
        assert copied.id != source.id
        assert copied.default_locale_id == locale.id
        assert copied.domain == f"http://{copied.node_id}.localhost"
        assert copied.domain != source.domain
        assert copied.node.name == f"copy-of-{source.node.name}"

    async def test_rejects_copying_site_under_non_folder(
        self,
        services: ServiceFactory,
        site_test_data,
        create_site: SiteFactory,
    ) -> None:
        workspace, _ = site_test_data
        site = await create_site(workspace.id)
        non_folder = await services.nodes.create(
            CreateNodeInput(
                name=f"site-child-{uuid4().hex}",
                parent_id=workspace.id,
                node_type=NodeType.TEMPLATE,
            )
        )

        with pytest.raises(ConflictError, match="cannot be created under"):
            await services.copy.copy(site.node_id, non_folder.id)
