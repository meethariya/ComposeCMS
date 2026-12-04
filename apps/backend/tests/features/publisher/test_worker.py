import asyncio
from uuid import UUID, uuid4

import pytest
from sqlalchemy import delete, select

from app.core.field_types.base import NodeType, PublishStatus
from app.db.database import AsyncSessionLocal, EdgeAsyncSessionLocal, WorkerAsyncSessionLocal
from app.features.edge.models import PublishedItem, PublishedPage
from app.features.items.graphql import ItemInput, PublishItemInput
from app.features.layout.graphql import CreateLayoutInput, UpdateLayoutInput
from app.features.nodes.graphql import CreateNodeInput
from app.features.placeholder.graphql import CreatePlaceholderInput
from app.features.placement.graphql import (
    CreatePlacementInput,
    PlacementOrder,
    PlacementPosition,
)
from app.features.publisher.models import PublishJob
from app.features.rendering.graphql import CreateRenderingInput
from app.features.templates.graphql import UpdateTemplateInput
from app.graphql.services import EdgeServiceFactory, ServiceFactory


async def wait_for_jobs(job_ids: list[UUID], terminal_statuses: set[str], timeout: float = 20):
    async with asyncio.timeout(timeout):
        while True:
            async with AsyncSessionLocal() as db:
                services = ServiceFactory(db)
                jobs = [await services.publish_job.get_by_id(job_id) for job_id in job_ids]
            statuses = {job.id: job.status.value for job in jobs if job is not None}
            if all(statuses.get(job_id) in terminal_statuses for job_id in job_ids):
                return statuses
            await asyncio.sleep(0.05)


async def create_job(services: ServiceFactory, item_id: UUID, include_datasources: bool = False):
    return await services.publish_job.create_publish_job(
        PublishItemInput(
            item_id=item_id,
            include_datasources=include_datasources,
            include_children=False,
        )
    )


async def create_presentation_item(
    services: ServiceFactory,
    workspace_id: UUID,
    template_id: UUID,
    name: str,
):
    return await services.items.create(
        ItemInput(
            node=CreateNodeInput(
                name=name,
                parent_id=workspace_id,
                node_type=NodeType.ITEM,
            ),
            template_id=template_id,
        )
    )


@pytest.mark.asyncio
async def test_single_job_is_completed_with_datasource(
    running_app, services: ServiceFactory, publisher_workspace
):
    _, _, item = publisher_workspace
    job = await create_job(services, item.id, include_datasources=True)

    statuses = await wait_for_jobs(
        [job.id],
        {PublishStatus.COMPLETED.value},
    )
    assert statuses[job.id] == PublishStatus.COMPLETED.value

    async with WorkerAsyncSessionLocal() as db:
        stored = await db.get(PublishJob, job.id)
        assert stored is not None
        assert stored.status == PublishStatus.COMPLETED
        assert stored.error is None
        assert stored.include_datasources is True

    async with EdgeAsyncSessionLocal() as db:
        published = await db.scalar(select(PublishedItem).where(PublishedItem.item_id == item.id))
        assert published is not None


@pytest.mark.asyncio
async def test_publishes_item_presentation_with_datasource_placements(
    running_app,
    services: ServiceFactory,
    publisher_workspace,
    publisher_page_folder,
):
    workspace, template, item = publisher_workspace
    await services.nodes.move(item.node_id, publisher_page_folder.id)
    placeholder_keys = [f"main-{UUID(int=0).hex}", f"sidebar-{UUID(int=1).hex}"]
    placeholders = [
        await services.placeholder.create(
            CreatePlaceholderInput(
                node=CreateNodeInput(
                    name=f"placeholder-{index}-{uuid4().hex}",
                    parent_id=workspace.id,
                    node_type=NodeType.PLACEHOLDER,
                ),
                key=key,
            )
        )
        for index, key in enumerate(placeholder_keys)
    ]
    layout = await services.layout.create(
        CreateLayoutInput(
            node=CreateNodeInput(
                name=f"layout-{uuid4().hex}",
                parent_id=workspace.id,
                node_type=NodeType.LAYOUT,
            )
        )
    )
    await services.layout.update(
        layout.node_id,
        UpdateLayoutInput(placeholder_ids=[placeholder.id for placeholder in placeholders]),
    )
    await services.templates.update(template.id, UpdateTemplateInput(layout_id=layout.id))

    datasource_template = await services.templates.create(
        CreateNodeInput(
            name=f"datasource-template-{uuid4().hex}",
            parent_id=workspace.id,
            node_type=NodeType.TEMPLATE,
        )
    )
    rendering = await services.rendering.create(
        CreateRenderingInput(
            node=CreateNodeInput(
                name=f"rendering-{uuid4().hex}",
                parent_id=workspace.id,
                node_type=NodeType.RENDERING,
            ),
            component_name=(
                f"DatasourceComponent{uuid4().hex}".translate(
                    str.maketrans("0123456789", "ABCDEFGHIJ")
                )
            ),
            datasource_template_id=datasource_template.id,
        )
    )
    datasources = [
        await create_presentation_item(
            services,
            workspace.id,
            datasource_template.id,
            f"datasource-{index}-{uuid4().hex}",
        )
        for index in range(2)
    ]
    for placeholder in placeholders:
        for datasource in datasources:
            await services.placements.create(
                CreatePlacementInput(
                    item_id=item.id,
                    rendering_id=rendering.id,
                    placeholder_key=placeholder.key,
                    datasource_id=datasource.id,
                    order=PlacementOrder(position=PlacementPosition.LAST),
                )
            )

    runtime_page = await services.items.get_page(item.id)
    assert runtime_page is not None
    assert runtime_page.publishedAt is None
    assert [placeholder.key for placeholder in runtime_page.placeholders] == placeholder_keys
    expected_datasources = datasources * len(placeholders)
    runtime_datasources = [
        component.datasource
        for placeholder in runtime_page.placeholders
        for component in placeholder.components
        if component.datasource is not None
    ]
    assert [datasource.id for datasource in runtime_datasources] == [
        datasource.id for datasource in expected_datasources
    ]
    assert [datasource.name for datasource in runtime_datasources] == [
        datasource.node.name for datasource in expected_datasources
    ]
    assert all(datasource.published_at is None for datasource in runtime_datasources)

    job = await create_job(services, item.id, include_datasources=True)
    statuses = await wait_for_jobs(
        [job.id],
        {PublishStatus.COMPLETED.value, PublishStatus.FAILED.value},
    )
    assert statuses[job.id] == PublishStatus.COMPLETED.value

    published_item = await services.items.get_by_id(item.id)
    runtime_page_after_publish = await services.items.get_page(item.id)
    assert published_item is not None
    assert runtime_page_after_publish is not None
    assert runtime_page_after_publish.publishedAt == published_item.published_at

    try:
        async with EdgeAsyncSessionLocal() as db:
            page = await db.scalar(select(PublishedPage).where(PublishedPage.item_id == item.id))
            assert page is not None
            assert [placeholder.key for placeholder in page.presentation.placeholders] == (
                placeholder_keys
            )
            edge_page = await EdgeServiceFactory(db).published_pages.get_by_id(page.id)
            assert edge_page is not None
            assert edge_page.publishedAt == page.published_at

            for placeholder in page.presentation.placeholders:
                assert [component.datasource_id for component in placeholder.components] == [
                    datasource.id for datasource in datasources
                ]
                assert all(
                    component.component_name == rendering.component_name
                    for component in placeholder.components
                )

            for datasource in datasources:
                published_datasource = await db.scalar(
                    select(PublishedItem).where(PublishedItem.item_id == datasource.id)
                )
                assert published_datasource is not None
                assert published_datasource.name == datasource.node.name
    finally:
        async with EdgeAsyncSessionLocal() as db:
            item_ids = [item.id, *(datasource.id for datasource in datasources)]
            await db.execute(delete(PublishedPage).where(PublishedPage.item_id.in_(item_ids)))
            await db.execute(delete(PublishedItem).where(PublishedItem.item_id.in_(item_ids)))
            await db.commit()


@pytest.mark.asyncio
async def test_multiple_jobs_are_completed(
    running_app, services: ServiceFactory, publisher_workspace
):
    _, _, item = publisher_workspace
    jobs = [await create_job(services, item.id) for _ in range(3)]

    statuses = await wait_for_jobs(
        [job.id for job in jobs],
        {PublishStatus.COMPLETED.value},
    )
    assert set(statuses.values()) == {PublishStatus.COMPLETED.value}


@pytest.mark.asyncio
async def test_claimed_jobs_do_not_get_duplicate_execution(
    running_app, services: ServiceFactory, publisher_workspace, tmp_path, monkeypatch
):
    _, _, item = publisher_workspace
    processing_record = tmp_path / "processing-record.txt"
    monkeypatch.setenv("COMPOSECMS_TEST_PROCESSING_RECORD", str(processing_record))
    job = await create_job(services, item.id)

    async def job_status() -> str:
        async with asyncio.timeout(20):
            while True:
                async with AsyncSessionLocal() as db:
                    stored = await db.scalar(select(PublishJob).where(PublishJob.id == job.id))
                    assert stored is not None
                    if stored.status == PublishStatus.COMPLETED:
                        return stored.status.value
                await asyncio.sleep(0.05)

    assert await job_status() == PublishStatus.COMPLETED.value

    async with WorkerAsyncSessionLocal() as db:
        jobs = (await db.execute(select(PublishJob).where(PublishJob.id == job.id))).scalars()
        stored_jobs = list(jobs)
        assert len(stored_jobs) == 1
        assert stored_jobs[0].completed_at is not None

    async with EdgeAsyncSessionLocal() as db:
        published = await db.execute(select(PublishedItem).where(PublishedItem.item_id == item.id))
        assert len(published.scalars().all()) == 1

    assert processing_record.read_text(encoding="utf-8").splitlines() == [str(job.id)]


@pytest.mark.asyncio
async def test_idle_shutdown_and_restart(publisher_workspace):
    from app.main import app, lifespan

    _, _, item = publisher_workspace

    async with lifespan(app):
        assert app.state.publish_worker_manager.tasks
        assert all(not task.done() for task in app.state.publish_worker_manager.tasks)

    async with lifespan(app):
        async with AsyncSessionLocal() as db:
            stored = await db.execute(select(PublishJob).where(PublishJob.item_id == item.id))
            assert stored.scalars().first() is None


@pytest.mark.asyncio
async def test_startup_requeues_persisted_running_job(publisher_workspace, db_session):
    from app.main import app, lifespan

    _, _, item = publisher_workspace
    job = await db_session.run_sync(
        lambda session: PublishJob(item_id=item.id, status=PublishStatus.RUNNING)
    )
    db_session.add(job)
    await db_session.commit()

    async with lifespan(app):
        async with asyncio.timeout(20):
            while True:
                async with AsyncSessionLocal() as db:
                    stored = await db.get(PublishJob, job.id)
                    assert stored is not None
                    if stored.status == PublishStatus.COMPLETED:
                        break
                await asyncio.sleep(0.05)

        async with AsyncSessionLocal() as db:
            stored = await db.get(PublishJob, job.id)
            assert stored is not None
            assert stored.started_at is not None
            assert stored.status == PublishStatus.COMPLETED
