from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

import strawberry

from app.features.language.graphql import LocaleType
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType, UpdateNodeInput

if TYPE_CHECKING:
    from app.graphql.context import Context


@strawberry.type(name="Site")
class SiteType:
    id: UUID

    node_id: UUID
    node: NodeTypeType

    domain: str

    default_locale_id: UUID
    default_locale: LocaleType

    @strawberry.field
    async def locales(self, info: strawberry.Info["Context"]) -> list["LocaleType"]:
        return await info.context.services.site.get_all_locales(self.id)

    root_node_id: UUID | None
    root_node: NodeTypeType | None

    created_at: datetime
    updated_at: datetime


@strawberry.input
class CreateSiteInput:
    node: "CreateNodeInput"
    default_locale_id: UUID
    domain: str


@strawberry.input
class UpdateSiteInput:
    node: "UpdateNodeInput | None" = strawberry.UNSET
    default_locale_id: UUID | None = strawberry.UNSET
    root_node_id: UUID | None = strawberry.UNSET
    domain: str | None = strawberry.UNSET
