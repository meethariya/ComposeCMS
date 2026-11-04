import asyncio
import logging

from app.core.config import settings
from app.db.database import AsyncSessionLocal
from app.features.publisher.repository import PublishJobRepository
from app.features.publisher.worker import PublishWorker

logger = logging.getLogger(__name__)


class PublishWorkerManager:
    def __init__(self):
        self.stop_event = asyncio.Event()
        self.workers: list[PublishWorker] = []
        self.tasks: list[asyncio.Task] = []

    async def start(self) -> None:
        self.stop_event.clear()

        self.workers = [PublishWorker() for _ in range(settings.publish_worker_count)]

        self.tasks = [
            asyncio.create_task(
                worker.run(self.stop_event),
                name=f"publish-worker-{index + 1}",
            )
            for index, worker in enumerate(self.workers)
        ]

        logger.info(
            "Started %s publishing workers.",
            len(self.workers),
        )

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
            async with AsyncSessionLocal() as db:
                repository = PublishJobRepository(db)

                await repository.requeue_running_jobs(active_job_ids)
                await db.commit()

            logger.info("Requeued %s interrupted publishing jobs.", len(active_job_ids))

        logger.info(
            "Publishing workers stopped. Interrupted jobs: %s",
            len(active_job_ids),
        )
