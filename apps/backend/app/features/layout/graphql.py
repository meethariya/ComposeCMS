from datetime import datetime
from typing import TYPE_CHECKING, Annotated
from uuid import UUID

import strawberry

from app.features.nodes.graphql import CreateNodeInput, NodeTypeType, UpdateNodeInput

if TYPE_CHECKING:
    from app.features.placeholder.graphql import PlaceholderType


@strawberry.type(name="Layout")
class LayoutType:
    id: UUID

    node_id: UUID
    node: "NodeTypeType"

    placeholders: list[
        Annotated["PlaceholderType", strawberry.lazy("app.features.placeholder.graphql")]
    ]

    created_at: datetime
    updated_at: datetime


@strawberry.input
class CreateLayoutInput:
    node: "CreateNodeInput"


@strawberry.input
class UpdateLayoutInput:
    node: "UpdateNodeInput | None" = strawberry.UNSET
    placeholder_ids: list[UUID] | None = strawberry.UNSET
