import asyncio
import logging
from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID

from app.core.config import settings
from app.core.exceptions import NotFoundError
from app.core.field_types.base import PublishStatus
from app.db.database import (
    WorkerAsyncSessionLocal,
    WorkerEdgeAsyncSessionLocal,
)
from app.features.publisher.test_hooks import record_worker_job_processing, test_fault_point
from app.graphql.services import WorkerServiceFactory

logger = logging.getLogger(__name__)


class WorkerStatus(StrEnum):
    IDLE = "IDLE"
    PROCESSING = "PROCESSING"
    DEAD = "DEAD"


class PublishWorker:
    def __init__(self, name: str):
        self.name = name
        self.active_job_id: UUID | None = None
        self._status: WorkerStatus = WorkerStatus.IDLE

    @property
    def status(self) -> WorkerStatus:
        return self._status

    async def _claim_next_job(self) -> UUID | None:
        async with (
            WorkerAsyncSessionLocal() as authoring_db,
            WorkerEdgeAsyncSessionLocal() as edge_db,
        ):
            service_factory = WorkerServiceFactory(authoring_db, edge_db)

            job = await service_factory.publish_job.claim_next_job()
            if job is None:
                return None

            self.active_job_id = job.id
            self._status = WorkerStatus.PROCESSING

            return job.id

    async def process_job(self, job_id: UUID) -> None:
        record_worker_job_processing(str(job_id))
        async with (
            WorkerAsyncSessionLocal() as authoring_db,
            WorkerEdgeAsyncSessionLocal() as edge_db,
        ):
            service_factory = WorkerServiceFactory(authoring_db, edge_db)
            edge_committed = False

            job = await service_factory.publish_job.publish_job_repository.get_by_id(job_id)

            if job is None:
                # move on to next job
                self.active_job_id = None
                self._status = WorkerStatus.IDLE
                logger.error(f"Publish job not found: {job_id}")
                return

            try:
                await service_factory.publish_job.process_job(job, service_factory.published_pages)

                await edge_db.commit()
                edge_committed = True
                await test_fault_point("edge_after_commit")
                await authoring_db.commit()
                await test_fault_point("authoring_after_commit")

                job.status = PublishStatus.COMPLETED
                job.error = None
                job.completed_at = datetime.now(UTC)

                await service_factory.publish_job.publish_job_repository.update(job)
                await test_fault_point("final_before_commit")
                await authoring_db.commit()
                logger.info(f"Completed job: {job.id} for publishing.")

            except NotFoundError as e:
                await authoring_db.rollback()
                await edge_db.rollback()

                if edge_committed:
                    logger.exception(
                        f"Authoring operation failed after Edge commit. JobId: {job.id}"
                    )
                    raise

                job.status = PublishStatus.FAILED
                job.error = e.message
                job.completed_at = datetime.now(UTC)

                await service_factory.publish_job.publish_job_repository.update(job)
                await authoring_db.commit()

            except asyncio.CancelledError:
                await edge_db.rollback()
                await authoring_db.rollback()
                raise

            except Exception as e:
                await authoring_db.rollback()
                await edge_db.rollback()

                if edge_committed:
                    logger.exception(
                        f"Authoring operation failed after Edge commit. JobId: {job.id}"
                    )
                    raise

                job.status = PublishStatus.FAILED
                job.error = str(e)
                job.completed_at = datetime.now(UTC)

                await service_factory.publish_job.publish_job_repository.update(job)
                await authoring_db.commit()

    async def run(self, stop_event: asyncio.Event) -> None:
        while not stop_event.is_set():
            try:
                job_id = await self._claim_next_job()

                if job_id is None:
                    self._status = WorkerStatus.IDLE
                    try:
                        await asyncio.wait_for(
                            stop_event.wait(),
                            timeout=settings.publish_worker_poll_interval,
                        )
                    except TimeoutError:
                        pass
                else:
                    await self.process_job(job_id)

                    self.active_job_id = None
                    self._status = WorkerStatus.IDLE

            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception(f"{self.name} encountered an unexpected error. Stopping worker.")
                raise
