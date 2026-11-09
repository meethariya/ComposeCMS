from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import Select, String, and_, exists, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import InstrumentedAttribute, aliased
from sqlalchemy.sql.base import ExecutableOption
from strawberry import UNSET

from app.core.field_types.base import PublishStatus
from app.db.repository import BaseRepository
from app.features.items.models import Item
from app.features.nodes.models import Node

from .graphql import PublishJobSortField
from .models import PublishBatch, PublishJob

if TYPE_CHECKING:
    from .graphql import PublishJobFilterInput, PublishJobSortInput


class PublishJobRepository(BaseRepository[PublishJob]):
    SORT_COLUMNS: dict[
        PublishJobSortField, InstrumentedAttribute[PublishStatus | bool | datetime]
    ] = {
        PublishJobSortField.STATUS: PublishJob.status,
        PublishJobSortField.DATASOURCE: PublishJob.include_datasources,
        PublishJobSortField.CREATED_AT: PublishJob.created_at,
    }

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

    async def get_filtered(
        self,
        filters: "PublishJobFilterInput | None" = None,
        sort: "PublishJobSortInput | None" = None,
    ) -> list[PublishJob]:
        stmt = self._get_filtered_stmt(filters)

        sort_field = self._get_sort_field(sort)
        sort_column = self.SORT_COLUMNS[sort_field]
        descending = sort.descending if sort is not None else True

        if descending:
            stmt = stmt.order_by(sort_column.desc(), self.model.id.desc())
        else:
            stmt = stmt.order_by(sort_column.asc(), self.model.id.asc())

        result = await self.db.execute(stmt)
        return list(result.scalars().unique().all())

    async def get_page(
        self,
        filters: "PublishJobFilterInput | None",
        sort: "PublishJobSortInput | None",
        after: tuple[datetime | bool | PublishStatus, UUID] | None,
        limit: int,
    ) -> list[PublishJob]:
        stmt = self._get_filtered_stmt(filters)
        sort_field = self._get_sort_field(sort)
        sort_column = self.SORT_COLUMNS[sort_field]
        descending = sort.descending if sort is not None else True

        if after is not None:
            after_value, after_id = after
            if sort_field == PublishJobSortField.DATASOURCE:
                if descending and after_value:
                    stmt = stmt.where(
                        or_(
                            sort_column.is_(False),
                            and_(sort_column.is_(True), self.model.id < after_id),
                        )
                    )
                elif descending:
                    stmt = stmt.where(and_(sort_column.is_(False), self.model.id < after_id))
                elif not after_value:
                    stmt = stmt.where(
                        or_(
                            sort_column.is_(True),
                            and_(sort_column.is_(False), self.model.id > after_id),
                        )
                    )
                else:
                    stmt = stmt.where(and_(sort_column.is_(True), self.model.id > after_id))
            elif descending:
                stmt = stmt.where(
                    or_(
                        sort_column < after_value,
                        and_(sort_column == after_value, self.model.id < after_id),
                    )
                )
            else:
                stmt = stmt.where(
                    or_(
                        sort_column > after_value,
                        and_(sort_column == after_value, self.model.id > after_id),
                    )
                )

        if descending:
            stmt = stmt.order_by(sort_column.desc(), self.model.id.desc())
        else:
            stmt = stmt.order_by(sort_column.asc(), self.model.id.asc())

        result = await self.db.execute(stmt.limit(limit))
        return list(result.scalars().unique().all())

    async def count_filtered(self, filters: "PublishJobFilterInput | None") -> int:
        stmt = (
            self._get_filtered_stmt(filters)
            .with_only_columns(func.count(self.model.id))
            .order_by(None)
        )

        result = await self.db.execute(stmt)
        return result.scalar_one()

    @staticmethod
    def _get_sort_field(sort: "PublishJobSortInput | None") -> PublishJobSortField:
        if sort is not None and sort.field is not UNSET and sort.field is not None:
            return sort.field
        return PublishJobSortField.CREATED_AT

    def _get_filtered_stmt(
        self,
        filters: "PublishJobFilterInput | None",
    ) -> Select[tuple[PublishJob]]:
        stmt = select(self.model).join(self.model.item).join(Item.node)
        if filters:
            if (
                filters.search_text is not UNSET
                and filters.search_text is not None
                and filters.search_text.strip()
            ):
                search_text = filters.search_text.strip()
                search_text = f"%{search_text}%"

                stmt = stmt.where(
                    or_(
                        self.model.id.cast(String).ilike(search_text),
                        self.model.item_id.cast(String).ilike(search_text),
                        self.model.batch_id.cast(String).ilike(search_text),
                        Node.display_name.ilike(search_text),
                        Node.name.ilike(search_text),
                    )
                )

            if filters.status is not UNSET and filters.status is not None:
                stmt = stmt.where(self.model.status == filters.status)

            if filters.include_datasources is not UNSET and filters.include_datasources is not None:
                stmt = stmt.where(self.model.include_datasources == filters.include_datasources)

        return stmt


class PublishBatchRepository(BaseRepository[PublishBatch]):
    def __init__(self, db: AsyncSession):
        super().__init__(db, PublishBatch)
