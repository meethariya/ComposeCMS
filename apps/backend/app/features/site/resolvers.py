from typing import TYPE_CHECKING
from uuid import UUID

import strawberry
from strawberry import Info

from app.core.exceptions import ValidationError

from .graphql import CreateSiteInput, SiteType, UpdateSiteInput

if TYPE_CHECKING:
    from app.graphql import Context


@strawberry.type
class SiteQuery:
    @strawberry.field
    async def site(
        self,
        info: Info["Context"],
        id: UUID | None = None,
        node_id: UUID | None = None,
        path: str | None = None,
    ) -> "SiteType | None":
        if sum(value is not None for value in (id, node_id, path)) != 1:
            raise ValidationError("Provide exactly one of ID, Node ID, or Path.")

        if id is not None:
            return await info.context.services.site.get_by_id(id)
        if node_id is not None:
            return await info.context.services.site.get_by_node_id(node_id)
        if path is not None:
            return await info.context.services.site.get_by_path(path)
        return None

    @strawberry.field
    async def sites(self, info: Info["Context"]) -> list["SiteType"]:
        return await info.context.services.site.get_all()


@strawberry.type
class SiteMutation:
    @strawberry.mutation
    async def create_site(self, info: Info["Context"], input: CreateSiteInput) -> SiteType:
        return await info.context.services.site.create(input)

    @strawberry.mutation
    async def update_site(
        self, info: Info["Context"], id: UUID, input: UpdateSiteInput
    ) -> SiteType:
        return await info.context.services.site.update(id, input)

    @strawberry.mutation
    async def delete_site(self, info: Info["Context"], id: UUID) -> bool:
        return await info.context.services.site.delete(id)

    @strawberry.mutation
    async def add_locale(self, info: Info["Context"], site_id: UUID, locale_id: UUID) -> SiteType:
        return await info.context.services.site.add_locale(site_id, locale_id)

    @strawberry.mutation
    async def remove_locale(self, info: Info["Context"], site_id: UUID, locale_id: UUID) -> None:
        await info.context.services.site.remove_locale(site_id, locale_id)
