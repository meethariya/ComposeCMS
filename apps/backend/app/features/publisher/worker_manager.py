import asyncio
import logging

from app.core.config import settings
from app.db.database import WorkerAsyncSessionLocal
from app.features.publisher.repository import PublishJobRepository
from app.features.publisher.worker import PublishWorker

logger = logging.getLogger(__name__)


class PublishWorkerManager:
    def __init__(self):
        self.stop_event = asyncio.Event()
        self.workers: list[PublishWorker] = [
            PublishWorker(f"publish-worker-{index + 1}")
            for index, _ in enumerate(range(settings.publish_worker_count))
        ]
        self.tasks: list[asyncio.Task] = []

    async def start(self) -> None:
        self.stop_event.clear()

        async with WorkerAsyncSessionLocal() as db:
            repository = PublishJobRepository(db)

            job_ids = await repository.requeue_all_running_jobs()
            await db.commit()

            logger.info(f"Requeued {len(job_ids)} running publishing jobs on startup.")
            for job_id in job_ids:
                logger.info(f"Requeued job: {job_id}")

        self.tasks = [
            asyncio.create_task(
                worker.run(self.stop_event),
                name=worker.name,
            )
            for worker in self.workers
        ]

        logger.info(f"Started {len(self.workers)} publishing workers.")

    async def stop(self) -> None:
        logger.info("Stopping publishing workers.")

        # Prevent workers from claiming additional jobs.
        self.stop_event.set()

        # Interrupt workers processing active jobs.
        for task in self.tasks:
            task.cancel()

        await asyncio.gather(*self.tasks, return_exceptions=True)

        active_job_ids = [
            worker.active_job_id for worker in self.workers if worker.active_job_id is not None
        ]
        if active_job_ids:
            async with WorkerAsyncSessionLocal() as db:
                repository = PublishJobRepository(db)

                await repository.requeue_running_jobs(active_job_ids)
                await db.commit()

            logger.info(f"Requeued {len(active_job_ids)} interrupted publishing jobs.")

        logger.info(f"Publishing workers stopped. Interrupted jobs: {len(active_job_ids)}")
