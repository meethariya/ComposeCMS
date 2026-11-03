from datetime import UTC, datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy.orm import joinedload
from strawberry import UNSET

from app.core.exceptions import NotFoundError, ValidationError
from app.core.field_types.base import NodeType, PublishStatus
from app.features.items.graphql import PublishItemInput
from app.features.items.models import Item
from app.features.items.util import ItemUtil
from app.features.nodes.util import NodeUtil

from .mapper import published_job_model_to_type
from .models import PublishBatch, PublishJob
from .repository import PublishBatchRepository, PublishJobRepository

if TYPE_CHECKING:
    from .graphql import PublishJobType


class PublishJobService:
    def __init__(
        self,
        publish_job_repository: "PublishJobRepository",
        publish_batch_repository: "PublishBatchRepository",
        item_util: "ItemUtil",
        node_util: "NodeUtil",
    ) -> None:
        self.publish_job_repository = publish_job_repository
        self.publish_batch_repository = publish_batch_repository
        self.item_util = item_util
        self.node_util = node_util

    async def publish_item(self, input: "PublishItemInput") -> "PublishJobType":
        item: Item | None = None
        items: list[Item] = []

        if input.item_id is not None and input.item_id is not UNSET:
            item = await self.item_util.item_repository.get_by_id(
                input.item_id,
                joinedload(Item.template),
            )
            if item is None:
                raise NotFoundError("Item not found")

            items = [item]

        else:
            if input.node_id is not None and input.node_id is not UNSET:
                node = await self.node_util.get_by_id(input.node_id)
            elif input.path is not None and input.path is not UNSET:
                node = await self.node_util.get_by_path(input.path)
            else:
                raise ValidationError(
                    "Provide either Node ID or Item ID or path of the item to be published"
                )

            if node is None:
                raise NotFoundError("Node not found")

            node = node[0]

            if node.node_type == NodeType.ITEM:
                item = await self.item_util.item_repository.get_by_node_id(
                    node.id,
                    joinedload(Item.template),
                )

                if item is None:
                    raise NotFoundError("Item not found")

                items = [item]

            elif node.node_type == NodeType.FOLDER:
                if not input.include_children:
                    raise ValidationError(
                        "Folders can only be published when include_children is enabled"
                    )

                items = await self.item_util.item_repository.get_descendants(
                    node.path,
                    joinedload(Item.template),
                )

                if not items:
                    raise ValidationError("Folder contains no items to publish")

            else:
                raise ValidationError("Only items or folders can be published")

        if input.include_children and item is not None:
            descendants = await self.item_util.item_repository.get_descendants(
                item.node.path,
                joinedload(Item.template),
            )
            items.extend(descendants)

        if input.include_children:
            batch = await self.publish_batch_repository.create(PublishBatch())

            jobs = [
                PublishJob(
                    item_id=publish_item.id,
                    batch=batch,
                    include_datasources=input.include_datasources,
                )
                for publish_item in items
            ]

            jobs = await self.publish_job_repository.create_all(jobs)
            job = jobs[0]
        else:
            job = await self.publish_job_repository.create(
                PublishJob(
                    item_id=items[0].id,
                    batch_id=None,
                    include_datasources=input.include_datasources,
                )
            )

        await self.publish_job_repository.db.commit()

        return published_job_model_to_type(job)

    async def get_by_id(self, id: UUID) -> "PublishJobType | None":
        job = await self.publish_job_repository.get_by_id(id)
        if job is None:
            return None
        return published_job_model_to_type(job)

    async def get_all(self) -> list["PublishJobType"]:
        jobs = await self.publish_job_repository.get_all()
        return [published_job_model_to_type(job) for job in jobs]

    async def claim_next_job(self) -> PublishJob | None:
        job = await self.publish_job_repository.get_next_job()
        if job is None:
            return None

        now = datetime.now(UTC)
        job.status = PublishStatus.RUNNING
        job.started_at = now
        job.heartbeat_at = now

        job = await self.publish_job_repository.update(job)
        await self.publish_job_repository.db.commit()
        return job
