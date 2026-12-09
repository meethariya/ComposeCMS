from typing import TYPE_CHECKING, override
from uuid import UUID

from sqlalchemy.orm import selectinload
from strawberry import UNSET

from app.core.CopyableService import CopyableService, CopyContext
from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.core.field_types.base import NodeType
from app.features.language.mapper import locale_model_to_type
from app.features.nodes.mapper import create_input_to_model
from app.features.nodes.util import NodeUtil

from .mapper import site_model_to_type
from .models import Site, SiteLocale

if TYPE_CHECKING:
    from app.features.language.graphql import LocaleType
    from app.features.language.repository import LocaleRepository

    from .graphql import CreateSiteInput, SiteType, UpdateSiteInput
    from .repository import SiteLocaleRepository, SiteRepository


class SiteService(CopyableService):
    node_types = frozenset({NodeType.SITE})

    def __init__(
        self,
        site_repository: "SiteRepository",
        locale_repository: "LocaleRepository",
        site_locale_repository: "SiteLocaleRepository",
        node_util: NodeUtil,
    ):
        self.site_repository = site_repository
        self.locale_repository = locale_repository
        self.node_util = node_util
        self.site_locale_repository = site_locale_repository

    async def create(self, input: "CreateSiteInput") -> "SiteType":
        locale = await self.locale_repository.get_by_id(input.default_locale_id)
        if locale is None:
            raise NotFoundError("Locale not found", field="Default locale")

        if await self.site_repository.get_by_domain(input.domain) is not None:
            raise ConflictError("Domain is already in use.", field="Domain")

        node_model = create_input_to_model(input.node)
        node_model.node_type = NodeType.SITE
        node = await self.node_util.create_node(node_model)

        existing_parent_site = await self.node_util.get_ancestor_site(node.id)
        if existing_parent_site is not None:
            raise ValidationError("A site cannot be created under another site.")

        site = await self.site_repository.create(
            Site(
                node=node,
                node_id=node.id,
                domain=input.domain,
                default_locale=locale,
                default_locale_id=locale.id,
            )
        )
        await self.site_repository.db.commit()
        return site_model_to_type(site)

    async def get_by_id(self, id: UUID) -> "SiteType | None":
        site = await self.site_repository.get_by_id(id)
        return site_model_to_type(site) if site is not None else None

    async def get_by_node_id(self, node_id: UUID) -> "SiteType | None":
        site = await self.site_repository.get_by_node_id(node_id)
        return site_model_to_type(site) if site is not None else None

    async def get_by_path(self, path: str) -> "SiteType | None":
        site = await self.site_repository.get_by_path(path)
        if site is None:
            return None
        return site_model_to_type(site)

    async def get_all(self) -> list["SiteType"]:
        sites = await self.site_repository.get_all()
        return [site_model_to_type(site) for site in sites]

    async def update(self, id: UUID, input: "UpdateSiteInput") -> "SiteType":
        site = await self.site_repository.get_by_id(id)
        if site is None:
            raise NotFoundError("Site not found", field="Site")

        if input.node is not UNSET and input.node is not None:
            node, _ = await self.node_util.update_node(site.node, input.node)
            site.node = node

        if input.default_locale_id is not UNSET:
            if input.default_locale_id is None:
                raise ValidationError("Default locale cannot be null.", field="Default locale")
            locale = await self.locale_repository.get_by_id(input.default_locale_id)
            if locale is None:
                raise NotFoundError("Locale not found", field="Default locale")
            site.default_locale = locale
            site.default_locale_id = locale.id

        if input.domain is not UNSET:
            if input.domain is None:
                raise ValidationError("Domain cannot be null.", field="Domain")
            if input.domain != site.domain:
                existing_site = await self.site_repository.get_by_domain(input.domain)
                if existing_site is not None:
                    raise ConflictError("Domain is already in use.", field="Domain")
                site.domain = input.domain

        if input.root_node_id is not UNSET:
            if input.root_node_id is None:
                site.root_node_id = None
            else:
                root_node = await self.node_util.get_by_id(input.root_node_id)
                if root_node is None:
                    raise NotFoundError("Root node not found", field="Root node")
                if root_node[0].node_type != NodeType.FOLDER:
                    raise ValidationError("Root node must be a folder.", field="Root node")
                if not root_node[0].path.startswith(site.node.path):
                    raise ValidationError(
                        "Root node should be a descendant of the site node.", field="Root node"
                    )
                site.root_node = root_node[0]
                site.root_node_id = root_node[0].id

        site = await self.site_repository.update(site)
        await self.site_repository.db.commit()
        return site_model_to_type(site)

    async def delete(self, id: UUID) -> bool:
        site = await self.site_repository.get_by_id(id)
        if site is None:
            return False

        await self.node_util.delete(site.node)
        await self.site_repository.db.commit()
        return True

    async def add_locale(self, site_id: UUID, locale_id: UUID) -> "SiteType":
        site = await self.site_repository.get_by_id(site_id)
        if site is None:
            raise NotFoundError("Site not found", site_id=f"{site_id}")

        locale = await self.locale_repository.get_by_id(locale_id)
        if locale is None:
            raise NotFoundError("Locale not found", locale_id=f"{locale_id}")

        existing_record = await self.site_locale_repository.get_by_site_and_locale(
            site_id, locale_id
        )
        if existing_record is not None:
            raise ConflictError("This locale is already present for the given site.")

        site_locale = await self.site_locale_repository.create(
            SiteLocale(site_id=site_id, locale_id=locale_id)
        )

        await self.site_locale_repository.db.commit()
        return site_model_to_type(site_locale.site)

    async def get_all_locales(self, site_id: UUID) -> list["LocaleType"]:
        site_locales = await self.site_locale_repository.get_all_by_site(site_id)
        return [locale_model_to_type(site_locale.locale) for site_locale in site_locales]

    async def remove_locale(self, site_id: UUID, locale_id: UUID) -> None:
        await self.site_locale_repository.remove_by_site_and_locale(site_id, locale_id)
        await self.site_locale_repository.db.commit()

    @override
    async def copy(self, context: CopyContext) -> None:
        parent_node = await self.node_util.get_by_id(context.parent_node_id)
        if parent_node is None or parent_node[0].node_type != NodeType.FOLDER:
            raise ConflictError("Can copy a site inside folder only.")

        site = await self.site_repository.get_by_node_id(
            context.original_node_id, selectinload(Site.locales)
        )
        if site is None:
            raise NotFoundError("Site not found", field="Site")

        new_site = self.node_util.clone_model_instance(
            site,
            {"id", "created_at", "updated_at", "node_id", "locales"},
        )
        new_site.node_id = context.new_node.id
        new_site.domain = f"http://{context.new_node.id}.localhost"
        new_site = await self.site_repository.create(new_site)

        # copy all the locales as well
        await self.site_locale_repository.create_all(
            [SiteLocale(site_id=new_site.id, locale_id=locale.id) for locale in site.locales]
        )
