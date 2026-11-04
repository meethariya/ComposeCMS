from typing import TYPE_CHECKING
from uuid import UUID

import strawberry
from strawberry import Info

from app.features.items.graphql import PublishItemInput

from .graphql import PublishJobType

if TYPE_CHECKING:
    from app.graphql.context import Context


@strawberry.type
class PublishQuery:
    @strawberry.field
    async def publish_job(self, info: Info["Context"], id: UUID) -> "PublishJobType | None":
        return await info.context.services.publish_job.get_by_id(id)

    @strawberry.field
    async def publish_jobs(self, info: Info["Context"]) -> list["PublishJobType"]:
        return await info.context.services.publish_job.get_all()


@strawberry.type
class PublishMutation:
    @strawberry.mutation
    async def publish(self, info: Info["Context"], input: "PublishItemInput") -> "PublishJobType":
        # return await info.context.services.items.publish(
        #     input, info.context.edge_services.published_pages
        # )
        return await info.context.services.publish_job.create_publish_job(input)
