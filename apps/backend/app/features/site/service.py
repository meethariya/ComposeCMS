from typing import TYPE_CHECKING, override
from uuid import UUID

from strawberry import UNSET

from app.core.CopyableService import CopyableService, CopyContext
from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.core.field_types.base import NodeType
from app.features.nodes.mapper import create_input_to_model
from app.features.nodes.util import NodeUtil

from .mapper import site_model_to_type
from .models import Site

if TYPE_CHECKING:
    from app.features.language.repository import LocaleRepository

    from .graphql import CreateSiteInput, SiteType, UpdateSiteInput
    from .repository import SiteRepository


class SiteService(CopyableService):
    node_types = frozenset({NodeType.SITE})

    def __init__(
        self,
        site_repository: "SiteRepository",
        locale_repository: "LocaleRepository",
        node_util: NodeUtil,
    ):
        self.site_repository = site_repository
        self.locale_repository = locale_repository
        self.node_util = node_util

    async def create(self, input: "CreateSiteInput") -> "SiteType":
        locale = await self.locale_repository.get_by_id(input.default_locale_id)
        if locale is None:
            raise NotFoundError("Locale not found", field="Default locale")

        node_model = create_input_to_model(input.node)
        node_model.node_type = NodeType.SITE
        node = await self.node_util.create_node(node_model)

        site = await self.site_repository.create(
            Site(
                node=node,
                node_id=node.id,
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
        if site is not None:
            return site_model_to_type(site)

        if await self.node_util.get_by_path(path) is None:
            raise NotFoundError("Node not found", field="Node")
        return None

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

    @override
    async def copy(self, context: CopyContext) -> None:
        parent_node = await self.node_util.get_by_id(context.parent_node_id)
        if parent_node is None or parent_node[0].node_type != NodeType.FOLDER:
            raise ConflictError("Can copy a site inside folder only.")

        site = await self.site_repository.get_by_node_id(context.original_node_id)
        if site is None:
            raise NotFoundError("Site not found", field="Site")

        new_site = self.node_util.clone_model_instance(
            site,
            {"id", "created_at", "updated_at", "node_id"},
        )
        new_site.node_id = context.new_node.id
        await self.site_repository.create(new_site)
