import asyncio
import logging
from datetime import UTC, datetime
from uuid import UUID

from app.core.config import settings
from app.core.exceptions import NotFoundError
from app.core.field_types.base import PublishStatus
from app.db.database import AsyncSessionLocal, EdgeAsyncSessionLocal

# from app.features.publisher.repository import PublishJobRepository
from app.graphql.services import WorkerServiceFactory

logger = logging.getLogger(__name__)


class PublishWorker:
    def __init__(self, heartbeat_interval: int = 30):
        self.heartbeat_interval = heartbeat_interval
        self.active_job_id: UUID | None = None

    async def _heartbeat(self, job_id: UUID) -> None:
        while True:
            await asyncio.sleep(self.heartbeat_interval)

            try:
                async with AsyncSessionLocal() as db:
                    # await PublishJobRepository(db).update_heartbeat(job_id)
                    await db.commit()
            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception("Failed to update heartbeat. JobId: %s", job_id)
                raise

    async def _claim_next_job(self) -> UUID | None:
        async with AsyncSessionLocal() as authoring_db, EdgeAsyncSessionLocal() as edge_db:
            service_factory = WorkerServiceFactory(authoring_db, edge_db)

            job = await service_factory.publish_job.claim_next_job()
            if job is None:
                return None

            self.active_job_id = job.id

            return job.id

    async def process_job(self, job_id: UUID) -> None:
        async with AsyncSessionLocal() as authoring_db, EdgeAsyncSessionLocal() as edge_db:
            service_factory = WorkerServiceFactory(authoring_db, edge_db)

            job = await service_factory.publish_job.publish_job_repository.get_by_id(job_id)

            if job is None:
                raise NotFoundError(f"Publish job not found: {job_id}")

            heartbeat_task = asyncio.create_task(self._heartbeat(job.id))

            edge_committed = False

            try:
                await service_factory.publish_job.process_job(job, service_factory.published_pages)

                await edge_db.commit()
                edge_committed = True
                await authoring_db.commit()

                job.status = PublishStatus.COMPLETED
                job.error = None

            except NotFoundError as e:
                await authoring_db.rollback()
                await edge_db.rollback()

                failed_job = await service_factory.publish_job.publish_job_repository.get_by_id(
                    job.id
                )
                if failed_job is None:
                    raise RuntimeError("Publish job disappeared during processing.") from e

                failed_job.status = PublishStatus.FAILED
                failed_job.error = e.message
                job = failed_job

            except asyncio.CancelledError:
                await edge_db.rollback()
                await authoring_db.rollback()
                raise

            except Exception as e:
                await authoring_db.rollback()
                await edge_db.rollback()

                if edge_committed:
                    # Leave RUNNING. Stale-job recovery will retry.
                    logger.exception(f"Authoring commit failed after Edge commit. JobId: {job.id}")
                    raise

                failed_job = await service_factory.publish_job.publish_job_repository.get_by_id(
                    job.id
                )
                if failed_job is None:
                    raise RuntimeError("Publish job failed during processing.") from e

                failed_job.status = PublishStatus.FAILED
                failed_job.error = str(e)
                job = failed_job

            finally:
                heartbeat_task.cancel()
                try:
                    await heartbeat_task
                except asyncio.CancelledError:
                    pass
                except Exception:
                    logger.exception("Heartbeat task failed. JobId: %s", job.id)

            job.completed_at = datetime.now(UTC)

            await service_factory.publish_job.publish_job_repository.update(job)
            await authoring_db.commit()

    async def run(self, stop_event: asyncio.Event) -> None:
        while not stop_event.is_set():
            try:
                job_id = await self._claim_next_job()

                if job_id is not None:
                    try:
                        await self.process_job(job_id)
                    except asyncio.CancelledError:
                        raise
                    finally:
                        # Keep the ID if cancellation interrupted processing.
                        current_task = asyncio.current_task()
                        if current_task is not None and not current_task.cancelling():
                            self.active_job_id = None

                    continue

            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception("Worker encountered an error.")

            try:
                await asyncio.wait_for(
                    stop_event.wait(),
                    timeout=settings.publish_worker_poll_interval,
                )
            except TimeoutError:
                pass
