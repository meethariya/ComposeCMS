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
        async with (
            WorkerAsyncSessionLocal() as authoring_db,
            WorkerEdgeAsyncSessionLocal() as edge_db,
        ):
            service_factory = WorkerServiceFactory(authoring_db, edge_db)

            job = await service_factory.publish_job.publish_job_repository.get_by_id(job_id)

            edge_committed = False

            if job is None:
                self.active_job_id = None
                self._status = WorkerStatus.IDLE
                raise NotFoundError(f"Publish job not found: {job_id}")

            try:
                await service_factory.publish_job.process_job(job, service_factory.published_pages)

                await edge_db.commit()
                edge_committed = True
                await authoring_db.commit()

                job.status = PublishStatus.COMPLETED
                job.error = None
                job.completed_at = datetime.now(UTC)

                await service_factory.publish_job.publish_job_repository.update(job)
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

            except asyncio.CancelledError:
                raise
            except NotFoundError as e:
                logger.error(f"Publish job not found: {e}")
            except Exception:
                logger.exception("Worker encountered an error.")
            finally:
                current_task = asyncio.current_task()
                if current_task and not current_task.cancelling():
                    self.active_job_id = None
                    self._status = WorkerStatus.IDLE
