from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

import strawberry

from app.core.exceptions import NotFoundError
from app.core.field_types.base import PublishStatus
from app.features.items.graphql import ItemType

if TYPE_CHECKING:
    from apps.backend.app.graphql.context import Context


@strawberry.type(name="PublishJob")
class PublishJobType:
    id: UUID
    batch_id: UUID | None
    status: PublishStatus
    include_datasources: bool

    item_id: UUID

    @strawberry.field
    async def item(self, info: strawberry.Info["Context"]) -> "ItemType":
        item = await info.context.services.items.get_by_id(self.item_id)
        if item is None:
            raise NotFoundError("Item not found", field="item")
        return item

    started_at: datetime | None
    completed_at: datetime | None

    error: str | None

    created_at: datetime
    updated_at: datetime
