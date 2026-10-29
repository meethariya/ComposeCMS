from .graphql import PublishJobType
from .models import PublishJob


def published_job_model_to_type(job: "PublishJob") -> "PublishJobType":
    return PublishJobType(
        id=job.id,
        batch_id=job.batch_id,
        include_datasources=job.include_datasources,
        status=job.status,
        item_id=job.item_id,
        started_at=job.started_at,
        completed_at=job.completed_at,
        error=job.error,
        created_at=job.created_at,
        updated_at=job.updated_at,
    )
