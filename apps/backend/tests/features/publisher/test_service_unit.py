from uuid import uuid4

import pytest
from strawberry import UNSET

from app.core.exceptions import NotFoundError, ValidationError
from app.core.field_types.base import NodeType, PublishStatus
from app.features.items.graphql import ItemInput, PublishItemInput
from app.features.nodes.graphql import CreateNodeInput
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
        assert created in await services.publish_job.get_all()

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


def app_item_input(parent_id, template_id, name: str) -> ItemInput:
    return ItemInput(
        node=CreateNodeInput(
            name=name,
            parent_id=parent_id,
            node_type=NodeType.ITEM,
        ),
        template_id=template_id,
    )
