from typing import TYPE_CHECKING
from uuid import UUID

import strawberry
from strawberry import Info

from app.core.exceptions import ValidationError

from .graphql import PageJSON

if TYPE_CHECKING:
    from app.graphql.context import EdgeContext


@strawberry.type
class PublishedPageQuery:
    @strawberry.field
    async def layout(
        self, info: Info["EdgeContext"], path: str | None = None, id: UUID | None = None
    ) -> "PageJSON | None":
        if id is None and path is None:
            raise ValidationError("Either ID or Path must be provided.")
        if id is not None and path is not None:
            raise ValidationError("Provide either ID or Path only, not both.")

        if id is not None:
            return await info.context.services.published_pages.get_by_id(id)
        elif path is not None:
            return await info.context.services.published_pages.get_by_path(path)
        else:
            return None


@strawberry.type
class PublishedItem:
    @strawberry.field
    async def item(
        self, info: Info["EdgeContext"], path: str | None = None, id: UUID | None = None
    ):
        if id is None and path is None:
            raise ValidationError("Either ID or Path must be provided.")
        if id is not None and path is not None:
            raise ValidationError("Provide either ID or Path only, not both.")

        if id is not None:
            return await info.context.services.published_items.get_by_id(id)
        elif path is not None:
            return await info.context.services.published_items.get_by_path(path)
        else:
            return None
