from uuid import uuid4

import pytest
from strawberry import UNSET

from app.core.config import settings
from app.core.cursor import decode_cursor
from app.core.exceptions import NotFoundError, ValidationError
from app.core.field_types.base import NodeType, PublishStatus
from app.features.items.graphql import ItemInput, PublishItemInput
from app.features.nodes.graphql import CreateNodeInput
from app.features.publisher.graphql import (
    PublishJobFilterInput,
    PublishJobPaginationInput,
    PublishJobQueryInput,
    PublishJobSortField,
    PublishJobSortInput,
)
from app.graphql.services import ServiceFactory


def publish_input(**overrides) -> PublishItemInput:
    values = {
        "item_id": UNSET,
        "node_id": UNSET,
        "path": UNSET,
        "include_children": False,
        "include_datasources": False,
    }
    values.update(overrides)
    return PublishItemInput(**values)


async def create_publish_job(
    services: ServiceFactory,
    parent_id,
    template_id,
    name: str,
    include_datasources: bool = False,
):
    item = await services.items.create(
        app_item_input(
            parent_id=parent_id,
            template_id=template_id,
            name=name,
        )
    )
    return await services.publish_job.create_publish_job(
        publish_input(
            item_id=item.id,
            include_datasources=include_datasources,
        )
    )


class TestCreatePublishJob:
    async def test_creates_job_from_item_id(
        self,
        services: ServiceFactory,
        publisher_workspace,
    ) -> None:
        _, _, item = publisher_workspace

        job = await services.publish_job.create_publish_job(
            publish_input(item_id=item.id, include_datasources=True)
        )

        assert job.item_id == item.id
        assert job.include_datasources is True
        assert job.status == PublishStatus.QUEUED

    async def test_resolves_item_from_node_id(
        self,
        services: ServiceFactory,
        publisher_workspace,
    ) -> None:
        _, _, item = publisher_workspace

        job = await services.publish_job.create_publish_job(publish_input(node_id=item.node.id))

        assert job.item_id == item.id

    async def test_resolves_item_from_path(
        self,
        services: ServiceFactory,
        publisher_workspace,
    ) -> None:
        _, _, item = publisher_workspace

        job = await services.publish_job.create_publish_job(publish_input(path=item.node.path))

        assert job.item_id == item.id

    async def test_rejects_missing_item_id(self, services: ServiceFactory) -> None:
        with pytest.raises(NotFoundError, match="Item not found"):
            await services.publish_job.create_publish_job(publish_input(item_id=uuid4()))

    async def test_rejects_missing_publish_target(self, services: ServiceFactory) -> None:
        with pytest.raises(ValidationError, match="Provide either"):
            await services.publish_job.create_publish_job(publish_input())

    async def test_rejects_missing_node(self, services: ServiceFactory) -> None:
        with pytest.raises(NotFoundError, match="Node not found"):
            await services.publish_job.create_publish_job(publish_input(node_id=uuid4()))

    async def test_rejects_folder_without_children(
        self,
        services: ServiceFactory,
        publisher_workspace,
    ) -> None:
        workspace, _, _ = publisher_workspace

        with pytest.raises(ValidationError, match="include_children"):
            await services.publish_job.create_publish_job(publish_input(node_id=workspace.id))

    async def test_rejects_empty_folder(
        self,
        services: ServiceFactory,
        publisher_workspace,
    ) -> None:
        workspace, _, item = publisher_workspace
        empty_folder = await services.nodes.create(
            CreateNodeInput(
                name=f"empty-{uuid4().hex}",
                parent_id=workspace.id,
                node_type=NodeType.FOLDER,
            )
        )
        await services.nodes.delete(item.node.id)

        with pytest.raises(ValidationError, match="contains no items"):
            await services.publish_job.create_publish_job(
                publish_input(node_id=empty_folder.id, include_children=True)
            )

    async def test_rejects_unsupported_node_type(
        self,
        services: ServiceFactory,
        publisher_workspace,
    ) -> None:
        workspace, _, _ = publisher_workspace
        media = await services.nodes.create(
            CreateNodeInput(
                name=f"media-{uuid4().hex}",
                parent_id=workspace.id,
                node_type=NodeType.MEDIA,
            )
        )

        with pytest.raises(ValidationError, match="Only items or folders"):
            await services.publish_job.create_publish_job(publish_input(node_id=media.id))

    async def test_creates_batch_for_folder_children(
        self,
        services: ServiceFactory,
        publisher_workspace,
    ) -> None:
        workspace, template, _ = publisher_workspace
        folder = await services.nodes.create(
            CreateNodeInput(
                name=f"folder-{uuid4().hex}",
                parent_id=workspace.id,
                node_type=NodeType.FOLDER,
            )
        )
        for index in range(2):
            await services.items.create(
                app_item_input(
                    parent_id=folder.id,
                    template_id=template.id,
                    name=f"child-{index}-{uuid4().hex}",
                )
            )

        first_job = await services.publish_job.create_publish_job(
            publish_input(node_id=folder.id, include_children=True)
        )
        assert first_job.batch_id is not None
        jobs = await services.publish_job.publish_job_repository.get_by_batch_id(first_job.batch_id)

        assert first_job.batch_id is not None
        assert len(jobs) == 2
        assert {job.item_id for job in jobs}

    async def test_item_children_are_added(
        self,
        services: ServiceFactory,
        publisher_workspace,
    ) -> None:
        _, template, item = publisher_workspace
        child = await services.items.create(
            app_item_input(
                parent_id=item.node.id,
                template_id=template.id,
                name=f"child-{uuid4().hex}",
            )
        )

        first_job = await services.publish_job.create_publish_job(
            publish_input(item_id=item.id, include_children=True)
        )
        assert first_job.batch_id is not None
        jobs = await services.publish_job.publish_job_repository.get_by_batch_id(first_job.batch_id)

        assert {job.item_id for job in jobs} == {item.id, child.id}


class TestServiceQueriesAndClaims:
    async def test_get_by_id_and_get_all(
        self,
        services: ServiceFactory,
        publisher_workspace,
    ) -> None:
        _, _, item = publisher_workspace
        created = await services.publish_job.create_publish_job(publish_input(item_id=item.id))

        assert await services.publish_job.get_by_id(created.id) == created
        page = await services.publish_job.get_all(PublishJobQueryInput())
        assert created in page.results

        assert await services.publish_job.get_by_id(uuid4()) is None

    async def test_claim_next_job(
        self,
        services: ServiceFactory,
        publisher_workspace,
    ) -> None:
        _, _, item = publisher_workspace
        created = await services.publish_job.create_publish_job(publish_input(item_id=item.id))

        claimed = await services.publish_job.claim_next_job()

        assert claimed is not None
        assert claimed.id == created.id
        assert claimed.status == PublishStatus.RUNNING
        assert claimed.started_at is not None

    async def test_claim_returns_none(
        self,
        services: ServiceFactory,
    ) -> None:
        assert await services.publish_job.claim_next_job() is None


class TestPublishJobPagination:
    async def test_pages_results_and_emits_versioned_cursor(
        self,
        services: ServiceFactory,
        publisher_workspace,
    ) -> None:
        workspace, template, _ = publisher_workspace
        jobs = [
            await create_publish_job(
                services,
                workspace.id,
                template.id,
                f"page-{index}-{uuid4().hex}",
            )
            for index in range(5)
        ]
        query = PublishJobQueryInput(
            sort=PublishJobSortInput(
                field=PublishJobSortField.CREATED_AT,
                descending=False,
            ),
            pagination=PublishJobPaginationInput(rows_per_page=2),
        )

        first_page = await services.publish_job.get_all(query)

        assert first_page.total_count == len(jobs)
        assert len(first_page.results) == 2
        assert first_page.page_info.has_next_page is True
        assert first_page.page_info.end_cursor is not None
        cursor_payload = decode_cursor(
            first_page.page_info.end_cursor,
            settings.publish_cursor_secret.get_secret_value(),
        )
        assert cursor_payload["version"] == 1
        assert cursor_payload["total_count"] == len(jobs)
        assert cursor_payload["sort"] == {"field": "CREATED_AT", "descending": False}
        assert cursor_payload["last"] == {
            "value": first_page.results[-1].created_at.isoformat(),
            "id": str(first_page.results[-1].id),
        }

        second_page = await services.publish_job.get_all(
            PublishJobQueryInput(
                sort=query.sort,
                pagination=PublishJobPaginationInput(
                    rows_per_page=2,
                    end_cursor=first_page.page_info.end_cursor,
                ),
            )
        )
        assert second_page.total_count == len(jobs)
        assert len(second_page.results) == 2
        assert second_page.page_info.has_next_page is True

        last_page = await services.publish_job.get_all(
            PublishJobQueryInput(
                sort=query.sort,
                pagination=PublishJobPaginationInput(
                    rows_per_page=2,
                    end_cursor=second_page.page_info.end_cursor,
                ),
            )
        )
        assert len(last_page.results) == 1
        assert last_page.page_info.has_next_page is False
        assert last_page.page_info.end_cursor is not None

        returned_ids = [
            job.id for page in (first_page, second_page, last_page) for job in page.results
        ]
        expected_ids = [
            job.id
            for job in sorted(
                await services.publish_job.publish_job_repository.get_filtered(sort=query.sort),
                key=lambda job: (job.created_at, job.id),
            )
        ]
        assert returned_ids == expected_ids

        empty_page = await services.publish_job.get_all(
            PublishJobQueryInput(
                sort=query.sort,
                pagination=PublishJobPaginationInput(
                    rows_per_page=2,
                    end_cursor=last_page.page_info.end_cursor,
                ),
            )
        )
        assert empty_page.results == []
        assert empty_page.page_info.has_next_page is False
        assert empty_page.page_info.end_cursor is None

    async def test_filters_jobs_and_reports_filtered_total_count(
        self,
        services: ServiceFactory,
        publisher_workspace,
    ) -> None:
        workspace, template, _ = publisher_workspace
        target_completed = await create_publish_job(
            services,
            workspace.id,
            template.id,
            f"pagination-target-completed-{uuid4().hex}",
            include_datasources=True,
        )
        target_queued = await create_publish_job(
            services,
            workspace.id,
            template.id,
            f"pagination-target-queued-{uuid4().hex}",
            include_datasources=True,
        )
        await create_publish_job(
            services,
            workspace.id,
            template.id,
            f"pagination-other-completed-{uuid4().hex}",
            include_datasources=True,
        )

        for job in (target_completed, target_queued):
            stored_job = await services.publish_job.publish_job_repository.get_by_id(job.id)
            assert stored_job is not None
            stored_job.status = PublishStatus.COMPLETED
        await services.publish_job.publish_job_repository.db.commit()

        filters = PublishJobFilterInput(
            search_text="pagination-target",
            status=PublishStatus.COMPLETED,
            include_datasources=True,
        )
        page = await services.publish_job.get_all(
            PublishJobQueryInput(
                filter=filters,
                pagination=PublishJobPaginationInput(rows_per_page=1),
            )
        )

        assert page.total_count == 2
        assert len(page.results) == 1
        assert page.page_info.has_next_page is True
        assert page.page_info.end_cursor is not None

        next_page = await services.publish_job.get_all(
            PublishJobQueryInput(
                filter=filters,
                pagination=PublishJobPaginationInput(
                    rows_per_page=1,
                    end_cursor=page.page_info.end_cursor,
                ),
            )
        )
        assert next_page.total_count == 2
        assert len(next_page.results) == 1
        assert next_page.page_info.has_next_page is False
        assert {page.results[0].id, next_page.results[0].id} == {
            target_completed.id,
            target_queued.id,
        }

    @pytest.mark.parametrize("descending", [False, True])
    async def test_datasource_sort_uses_id_as_cursor_tiebreaker(
        self,
        services: ServiceFactory,
        publisher_workspace,
        descending: bool,
    ) -> None:
        workspace, template, _ = publisher_workspace
        jobs = [
            await create_publish_job(
                services,
                workspace.id,
                template.id,
                f"datasource-sort-{index}-{uuid4().hex}",
                include_datasources=index >= 2,
            )
            for index in range(4)
        ]
        sort = PublishJobSortInput(
            field=PublishJobSortField.DATASOURCE,
            descending=descending,
        )
        results = []
        cursor = None
        while True:
            page = await services.publish_job.get_all(
                PublishJobQueryInput(
                    sort=sort,
                    pagination=PublishJobPaginationInput(
                        rows_per_page=1,
                        end_cursor=cursor if cursor is not None else UNSET,
                    ),
                )
            )
            results.extend(page.results)
            if not page.page_info.has_next_page:
                break
            cursor = page.page_info.end_cursor

        expected_ids = [
            job.id
            for job in sorted(
                jobs,
                key=lambda job: (job.include_datasources, job.id),
                reverse=descending,
            )
        ]
        assert [job.id for job in results] == expected_ids

    async def test_status_sort_and_cursor_rejects_different_query(
        self,
        services: ServiceFactory,
        publisher_workspace,
    ) -> None:
        workspace, template, _ = publisher_workspace
        jobs = [
            await create_publish_job(
                services,
                workspace.id,
                template.id,
                f"status-sort-{index}-{uuid4().hex}",
            )
            for index in range(4)
        ]
        statuses = list(PublishStatus)
        for job, status in zip(jobs, statuses, strict=True):
            stored_job = await services.publish_job.publish_job_repository.get_by_id(job.id)
            assert stored_job is not None
            stored_job.status = status
        await services.publish_job.publish_job_repository.db.commit()

        sort = PublishJobSortInput(
            field=PublishJobSortField.STATUS,
            descending=False,
        )
        first_page = await services.publish_job.get_all(
            PublishJobQueryInput(
                sort=sort,
                pagination=PublishJobPaginationInput(rows_per_page=2),
            )
        )
        assert [job.status for job in first_page.results] == statuses[:2]
        assert first_page.page_info.end_cursor is not None

        next_page = await services.publish_job.get_all(
            PublishJobQueryInput(
                sort=sort,
                pagination=PublishJobPaginationInput(
                    rows_per_page=2,
                    end_cursor=first_page.page_info.end_cursor,
                ),
            )
        )
        assert [job.status for job in next_page.results] == statuses[2:]
        assert next_page.page_info.has_next_page is False

        with pytest.raises(ValidationError, match="Invalid pagination cursor"):
            await services.publish_job.get_all(
                PublishJobQueryInput(
                    sort=PublishJobSortInput(
                        field=PublishJobSortField.STATUS,
                        descending=True,
                    ),
                    pagination=PublishJobPaginationInput(
                        rows_per_page=2,
                        end_cursor=first_page.page_info.end_cursor,
                    ),
                )
            )

        with pytest.raises(ValidationError, match="Invalid pagination cursor"):
            await services.publish_job.get_all(
                PublishJobQueryInput(
                    sort=sort,
                    filter=PublishJobFilterInput(status=PublishStatus.FAILED),
                    pagination=PublishJobPaginationInput(
                        rows_per_page=2,
                        end_cursor=first_page.page_info.end_cursor,
                    ),
                )
            )

    async def test_rejects_malformed_cursor_and_invalid_page_sizes(
        self,
        services: ServiceFactory,
    ) -> None:
        with pytest.raises(ValidationError, match="Invalid pagination cursor"):
            await services.publish_job.get_all(
                PublishJobQueryInput(
                    pagination=PublishJobPaginationInput(
                        end_cursor="not-a-valid-cursor",
                    )
                )
            )

        with pytest.raises(ValidationError, match="positive integer"):
            PublishJobPaginationInput(rows_per_page=0)

        with pytest.raises(ValidationError, match="more than 50"):
            PublishJobPaginationInput(rows_per_page=51)


def app_item_input(parent_id, template_id, name: str) -> ItemInput:
    return ItemInput(
        node=CreateNodeInput(
            name=name,
            parent_id=parent_id,
            node_type=NodeType.ITEM,
        ),
        template_id=template_id,
    )
