from typing import TYPE_CHECKING
from uuid import UUID

from app.features.items.util import ItemUtil

from .mapper import published_job_model_to_type
from .repository import PublishBatchRepository, PublishJobRepository

if TYPE_CHECKING:
    from .graphql import PublishJobType


class PublishJobService:
    def __init__(
        self,
        publish_job_repository: "PublishJobRepository",
        publish_batch_repository: "PublishBatchRepository",
        item_util: "ItemUtil",
    ) -> None:
        self.publish_job_repository = publish_job_repository
        self.publish_batch_repository = publish_batch_repository
        self.item_util = item_util

    async def get_by_id(self, id: UUID) -> "PublishJobType | None":
        job = await self.publish_job_repository.get_by_id(id)
        if job is None:
            return None
        return published_job_model_to_type(job)

    async def get_all(self) -> list["PublishJobType"]:
        jobs = await self.publish_job_repository.get_all()
        return [published_job_model_to_type(job) for job in jobs]
