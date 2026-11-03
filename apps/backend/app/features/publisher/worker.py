from .models import PublishJob
from .service import PublishJobService


class PublishWorker:
    def __init__(self, publish_job_service: PublishJobService):
        self.publish_job_service = publish_job_service

    async def process_job(self, job: PublishJob) -> None: ...
