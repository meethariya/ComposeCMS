from uuid import UUID

from sqlalchemy import exists, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import aliased
from sqlalchemy.sql.base import ExecutableOption

from app.core.field_types.base import PublishStatus
from app.db.repository import BaseRepository
from app.features.items.models import Item
from app.features.nodes.models import Node

from .models import PublishBatch, PublishJob


class PublishJobRepository(BaseRepository[PublishJob]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, PublishJob)

    async def get_by_item_id(self, item_id: UUID, *options: ExecutableOption) -> list[PublishJob]:
        stmt = (
            select(self.model).where(self.model.item_id == item_id).order_by(self.model.started_at)
        )
        if options:
            stmt = stmt.options(*options)

        result = await self.db.execute(stmt)

        return list(result.scalars().unique().all())

    async def get_by_batch_id(self, batch_id: UUID, *options: ExecutableOption) -> list[PublishJob]:
        stmt = (
            select(self.model)
            .where(self.model.batch_id == batch_id)
            .order_by(self.model.started_at)
        )
        if options:
            stmt = stmt.options(*options)

        result = await self.db.execute(stmt)

        return list(result.scalars().unique().all())

    async def get_next_job(self) -> PublishJob | None:
        CandidateNode = aliased(Node)
        AncestorNode = aliased(Node)

        stmt = (
            select(PublishJob)
            .join(Item, PublishJob.item_id == Item.id)
            .join(CandidateNode, Item.node_id == CandidateNode.id)
            .where(PublishJob.status == PublishStatus.QUEUED)
            .where(
                ~exists(
                    select(1)
                    .select_from(PublishJob)
                    .join(Item, PublishJob.item_id == Item.id)
                    .join(AncestorNode, Item.node_id == AncestorNode.id)
                    .where(
                        PublishJob.status == PublishStatus.QUEUED,
                        CandidateNode.path.like(AncestorNode.path + "/%"),
                    )
                )
            )
            .order_by(PublishJob.created_at)
            .limit(1)
            .with_for_update(skip_locked=True)
        )

        return (await self.db.execute(stmt)).scalar_one_or_none()

    async def requeue_running_jobs(self, job_ids: list[UUID]) -> None:
        if not job_ids:
            return

        stmt = (
            update(PublishJob)
            .where(
                PublishJob.id.in_(job_ids),
                PublishJob.status == PublishStatus.RUNNING,
            )
            .values(
                status=PublishStatus.QUEUED,
                started_at=None,
                completed_at=None,
                error=None,
            )
        )

        await self.db.execute(stmt)

    async def requeue_all_running_jobs(self) -> list[UUID]:
        stmt = (
            update(self.model)
            .where(self.model.status == PublishStatus.RUNNING)
            .values(
                status=PublishStatus.QUEUED,
                started_at=None,
                completed_at=None,
                error=None,
            )
            .returning(self.model.id)
        )

        result = await self.db.execute(stmt)
        return [row for row in result.scalars().unique().all()]


class PublishBatchRepository(BaseRepository[PublishBatch]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, PublishBatch)
