from datetime import datetime
from uuid import UUID

import strawberry

from app.features.language.graphql import LocaleType
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType, UpdateNodeInput


@strawberry.type(name="Site")
class SiteType:
    id: UUID

    node_id: UUID
    node: NodeTypeType

    default_locale_id: UUID
    default_locale: LocaleType

    created_at: datetime
    updated_at: datetime


@strawberry.input
class CreateSiteInput:
    node: "CreateNodeInput"
    default_locale_id: UUID


@strawberry.input
class UpdateSiteInput:
    node: "UpdateNodeInput | None" = strawberry.UNSET
    default_locale_id: UUID | None = strawberry.UNSET
