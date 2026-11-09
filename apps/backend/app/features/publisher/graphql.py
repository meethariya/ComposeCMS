from datetime import datetime
from enum import StrEnum
from typing import TYPE_CHECKING
from uuid import UUID

import strawberry

from app.core.exceptions import NotFoundError, ValidationError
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


@strawberry.enum
class PublishJobSortField(StrEnum):
    STATUS = "STATUS"
    DATASOURCE = "DATASOURCE"
    CREATED_AT = "CREATED_AT"


@strawberry.input
class PublishJobPaginationInput:
    rows_per_page: int = 10
    end_cursor: str | None = strawberry.UNSET

    def __post_init__(self):
        if self.rows_per_page <= 0:
            raise ValidationError("Rows per page should be a valid positive integer.")

        if self.rows_per_page > 50:
            raise ValidationError("Rows per page can not be more than 50.")


@strawberry.input
class PublishJobSortInput:
    field: PublishJobSortField | None = strawberry.UNSET
    descending: bool = True


@strawberry.input
class PublishJobFilterInput:
    search_text: str | None = strawberry.UNSET
    status: PublishStatus | None = strawberry.UNSET
    include_datasources: bool | None = strawberry.UNSET


@strawberry.input
class PublishJobQueryInput:
    filter: PublishJobFilterInput | None = strawberry.UNSET
    sort: PublishJobSortInput | None = strawberry.UNSET
    pagination: PublishJobPaginationInput | None = strawberry.UNSET


@strawberry.type
class PublishJobPageInfo:
    has_next_page: bool
    end_cursor: str | None


@strawberry.type
class PublishJobs:
    total_count: int
    page_info: PublishJobPageInfo
    results: list[PublishJobType]
