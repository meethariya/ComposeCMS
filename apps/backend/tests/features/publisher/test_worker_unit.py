import asyncio
from uuid import UUID, uuid4

from sqlalchemy import select

from app.core.field_types.base import PublishStatus
from app.db.database import AsyncSessionLocal
from app.features.items.graphql import PublishItemInput
from app.features.publisher.graphql import PublishJobType
from app.features.publisher.models import PublishJob
from app.features.publisher.worker import PublishWorker, WorkerStatus
from app.features.publisher.worker_manager import PublishWorkerManager
from app.graphql.services import ServiceFactory


async def create_job(services: ServiceFactory, item_id: UUID) -> PublishJobType:
    return await services.publish_job.create_publish_job(
        PublishItemInput(
            item_id=item_id,
            include_datasources=False,
            include_children=False,
        )
    )


class TestPublishWorker:
    async def test_claim_next_job_returns_and_tracks_job(
        self,
        services: ServiceFactory,
        publisher_workspace,
    ) -> None:
        _, _, item = publisher_workspace
        job = await create_job(services, item.id)
        worker = PublishWorker("unit-worker")

        result = await worker._claim_next_job()

        assert result == job.id
        assert worker.active_job_id == job.id
        assert worker.status == WorkerStatus.PROCESSING

        async with AsyncSessionLocal() as db:
            persisted = await db.get(PublishJob, job.id)
            assert persisted is not None
            assert persisted.status == PublishStatus.RUNNING
            assert persisted.started_at is not None

    async def test_claim_next_job_returns_none(self) -> None:
        worker = PublishWorker("unit-worker")

        assert await worker._claim_next_job() is None
        assert worker.active_job_id is None
        assert worker.status == WorkerStatus.IDLE

    async def test_process_job_missing_job_is_skipped(self) -> None:
        worker = PublishWorker("unit-worker")
        worker.active_job_id = uuid4()
        worker._status = WorkerStatus.PROCESSING

        await worker.process_job(worker.active_job_id)

        assert worker.active_job_id is None
        assert worker.status == WorkerStatus.IDLE

    async def test_process_job_completes(
        self,
        services: ServiceFactory,
        publisher_workspace,
    ) -> None:
        _, _, item = publisher_workspace
        job = await create_job(services, item.id)
        worker = PublishWorker("unit-worker")
        assert await worker._claim_next_job() == job.id

        await worker.process_job(job.id)

        async with AsyncSessionLocal() as db:
            persisted = await db.get(PublishJob, job.id)
            assert persisted is not None
            assert persisted.status == PublishStatus.COMPLETED
            assert persisted.error is None
            assert persisted.completed_at is not None

        assert worker.active_job_id == job.id
        assert worker.status == WorkerStatus.PROCESSING

    async def test_run_stops_when_claimed_queue_is_empty(self) -> None:
        worker = PublishWorker("unit-worker")
        stop_event = asyncio.Event()
        stop_event.set()

        await worker.run(stop_event)

        assert worker.status == WorkerStatus.IDLE
        assert worker.active_job_id is None


class TestPublishWorkerManager:
    async def test_stop_requeues_active_jobs(
        self,
        db_session,
        publisher_workspace,
    ) -> None:
        _, _, item = publisher_workspace
        job = PublishJob(item_id=item.id, status=PublishStatus.RUNNING)
        db_session.add(job)
        await db_session.commit()

        manager = PublishWorkerManager()
        worker = PublishWorker("worker-1")
        worker.active_job_id = job.id
        manager.workers = [worker, PublishWorker("worker-2")]
        task = asyncio.create_task(asyncio.sleep(60))
        manager.tasks = [task]

        await manager.stop()

        assert task.cancelled()
        assert manager.stop_event.is_set()

        async with AsyncSessionLocal() as db:
            persisted = await db.get(PublishJob, job.id)
            assert persisted is not None
            assert persisted.status == PublishStatus.QUEUED
            assert persisted.started_at is None

    async def test_stop_without_active_jobs(self) -> None:
        manager = PublishWorkerManager()

        await manager.stop()

        assert manager.stop_event.is_set()
        assert manager.tasks == []

    async def test_claimed_jobs_are_unique(
        self,
        services: ServiceFactory,
        publisher_workspace,
    ) -> None:
        _, _, item = publisher_workspace
        await create_job(services, item.id)

        async with AsyncSessionLocal() as db:
            jobs = (
                await db.execute(select(PublishJob).where(PublishJob.item_id == item.id))
            ).scalars()
            persisted_jobs = list(jobs)

        assert len(persisted_jobs) == 1
