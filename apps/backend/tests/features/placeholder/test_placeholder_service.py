from collections.abc import AsyncIterator, Awaitable, Callable
from typing import Protocol
from uuid import UUID, uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from strawberry import UNSET

from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.core.field_types.base import NodeType
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType, UpdateNodeInput
from app.features.placeholder.graphql import (
    CreatePlaceholderInput,
    PlaceholderType,
    UpdatePlaceholderInput,
)
from app.features.rendering.graphql import CreateRenderingInput, RenderingType
from app.graphql.services import ServiceFactory


class PlaceholderFactory(Protocol):
    def __call__(
        self, parent_id: UUID, *, key: str | None = None
    ) -> Awaitable[PlaceholderType]: ...


RenderingFactory = Callable[[UUID], Awaitable[RenderingType]]


@pytest.fixture
async def placeholder_workspace(
    db_session: AsyncSession,
    services: ServiceFactory,
) -> AsyncIterator[NodeTypeType]:
    roots = [
        node for node in await services.nodes.node_repository.get_all() if node.parent_id is None
    ]
    root = (
        roots[0]
        if roots
        else await services.nodes.create(
            CreateNodeInput(name=f"test-root-{uuid4().hex}", node_type=NodeType.FOLDER)
        )
    )
    root_created = not roots
    workspace = await services.nodes.create(
        CreateNodeInput(
            name=f"test-workspace-{uuid4().hex}",
            parent_id=root.id,
            node_type=NodeType.FOLDER,
        )
    )
    try:
        yield workspace
    finally:
        await db_session.rollback()
        await services.nodes.delete(workspace.id)
        if root_created:
            await services.nodes.delete(root.id)


@pytest.fixture
def create_placeholder(services: ServiceFactory) -> PlaceholderFactory:
    async def create(parent_id: UUID, *, key: str | None = None) -> PlaceholderType:
        return await services.placeholder.create(
            CreatePlaceholderInput(
                node=CreateNodeInput(
                    name=f"placeholder-{uuid4().hex}",
                    parent_id=parent_id,
                    node_type=NodeType.PLACEHOLDER,
                ),
                key=key or f"placeholder_key_{uuid4().hex}",
            )
        )

    return create


@pytest.fixture
def create_rendering(services: ServiceFactory) -> RenderingFactory:
    async def create(parent_id: UUID) -> RenderingType:
        unique_name = uuid4().hex.translate(str.maketrans("0123456789", "abcdefghij"))
        return await services.rendering.create(
            CreateRenderingInput(
                node=CreateNodeInput(
                    name=f"rendering-{uuid4().hex}",
                    parent_id=parent_id,
                    node_type=NodeType.RENDERING,
                ),
                component_name=f"test_component_{unique_name}",
            )
        )

    return create


class TestCreatePlaceholder:
    async def test_creates_placeholder_node_and_persists_key(
        self,
        services: ServiceFactory,
        placeholder_workspace: NodeTypeType,
        create_placeholder: PlaceholderFactory,
    ) -> None:
        placeholder = await create_placeholder(placeholder_workspace.id)
        persisted = await services.placeholder.get_by_id(placeholder.id)

        assert persisted is not None
        assert persisted.id == placeholder.id
        assert persisted.key == placeholder.key
        assert persisted.node.node_type == NodeType.PLACEHOLDER
        assert persisted.node.parent_id == placeholder_workspace.id
        assert persisted.node.path == f"{placeholder_workspace.path}/{persisted.node.name}"

    async def test_rejects_duplicate_or_invalid_key(
        self,
        placeholder_workspace: NodeTypeType,
        create_placeholder: PlaceholderFactory,
    ) -> None:
        existing = await create_placeholder(placeholder_workspace.id)

        with pytest.raises(ConflictError, match="already taken"):
            await create_placeholder(placeholder_workspace.id, key=existing.key)

        with pytest.raises(ValidationError):
            await create_placeholder(placeholder_workspace.id, key="not a valid key")

    async def test_rejects_placeholder_under_non_folder_parent(
        self,
        placeholder_workspace: NodeTypeType,
        create_placeholder: PlaceholderFactory,
        create_rendering: RenderingFactory,
    ) -> None:
        rendering = await create_rendering(placeholder_workspace.id)

        with pytest.raises(ConflictError, match="cannot be created under"):
            await create_placeholder(rendering.node.id)


class TestGetPlaceholder:
    async def test_gets_placeholder_by_id_node_id_and_path(
        self,
        services: ServiceFactory,
        placeholder_workspace: NodeTypeType,
        create_placeholder: PlaceholderFactory,
    ) -> None:
        placeholder = await create_placeholder(placeholder_workspace.id)

        by_id = await services.placeholder.get_by_id(placeholder.id)
        by_node_id = await services.placeholder.get_by_node_id(placeholder.node.id)
        by_path = await services.placeholder.get_by_path(placeholder.node.path)

        assert by_id is not None and by_id.id == placeholder.id
        assert by_node_id is not None and by_node_id.id == placeholder.id
        assert by_path is not None and by_path.id == placeholder.id
        assert await services.placeholder.get_by_id(uuid4()) is None
        assert await services.placeholder.get_by_node_id(uuid4()) is None

    async def test_missing_path_raises_and_non_placeholder_path_returns_none(
        self,
        services: ServiceFactory,
        placeholder_workspace: NodeTypeType,
    ) -> None:
        with pytest.raises(NotFoundError, match="Node not found"):
            await services.placeholder.get_by_path(f"/missing-{uuid4().hex}")

        assert await services.placeholder.get_by_path(placeholder_workspace.path) is None


class TestUpdatePlaceholder:
    async def test_updates_node_and_key_and_preserves_unsupplied_fields(
        self,
        services: ServiceFactory,
        placeholder_workspace: NodeTypeType,
        create_placeholder: PlaceholderFactory,
    ) -> None:
        placeholder = await create_placeholder(placeholder_workspace.id)
        new_name = f"renamed-{uuid4().hex}"
        new_key = f"updated_key_{uuid4().hex}"

        updated = await services.placeholder.update(
            placeholder.node.id,
            UpdatePlaceholderInput(
                node=UpdateNodeInput(name=new_name, display_name="Main content"),
                key=new_key,
            ),
        )

        assert updated is not None
        assert updated.id == placeholder.id
        assert updated.key == new_key
        assert updated.node.name == new_name
        assert updated.node.display_name == "Main content"
        assert updated.node.path == f"{placeholder_workspace.path}/{new_name}"

        unchanged = await services.placeholder.update(placeholder.node.id, UpdatePlaceholderInput())
        assert unchanged is not None
        assert unchanged.key == new_key
        assert unchanged.node.name == new_name

    async def test_rejects_duplicate_or_invalid_key(
        self,
        services: ServiceFactory,
        placeholder_workspace: NodeTypeType,
        create_placeholder: PlaceholderFactory,
    ) -> None:
        first = await create_placeholder(placeholder_workspace.id)
        second = await create_placeholder(placeholder_workspace.id)

        with pytest.raises(ConflictError, match="already taken"):
            await services.placeholder.update(second.node.id, UpdatePlaceholderInput(key=first.key))

        with pytest.raises(ValidationError):
            await services.placeholder.update(
                second.node.id, UpdatePlaceholderInput(key="invalid key")
            )

    async def test_raises_not_found_for_missing_placeholder(self, services: ServiceFactory) -> None:
        with pytest.raises(NotFoundError, match="Placeholder not found"):
            await services.placeholder.update(uuid4(), UpdatePlaceholderInput())


class TestAllowedRenderings:
    async def test_assigns_allowed_renderings_by_rendering_id_and_node_id(
        self,
        services: ServiceFactory,
        placeholder_workspace: NodeTypeType,
        create_placeholder: PlaceholderFactory,
        create_rendering: RenderingFactory,
    ) -> None:
        placeholder = await create_placeholder(placeholder_workspace.id)
        first = await create_rendering(placeholder_workspace.id)
        second = await create_rendering(placeholder_workspace.id)

        updated = await services.placeholder.update(
            placeholder.node.id,
            UpdatePlaceholderInput(allowed_rendering_ids=[first.id]),
        )
        assert updated is not None
        assert {
            rendering.id
            for rendering in await services.placeholder.get_allowed_renderings(placeholder.id)
        } == {first.id}

        await services.placeholder.update(
            placeholder.node.id,
            UpdatePlaceholderInput(allowed_rendering_ids=[second.node.id]),
        )
        assert {
            rendering.id
            for rendering in await services.placeholder.get_allowed_renderings(placeholder.id)
        } == {second.id}

    @pytest.mark.parametrize("rendering_ids", [[], None])
    async def test_clears_allowed_renderings(
        self,
        services: ServiceFactory,
        placeholder_workspace: NodeTypeType,
        create_placeholder: PlaceholderFactory,
        create_rendering: RenderingFactory,
        rendering_ids: list[UUID] | None,
    ) -> None:
        placeholder = await create_placeholder(placeholder_workspace.id)
        rendering = await create_rendering(placeholder_workspace.id)
        await services.placeholder.update(
            placeholder.node.id,
            UpdatePlaceholderInput(allowed_rendering_ids=[rendering.id]),
        )

        await services.placeholder.update(
            placeholder.node.id,
            UpdatePlaceholderInput(allowed_rendering_ids=rendering_ids),
        )

        assert await services.placeholder.get_allowed_renderings(placeholder.id) == []

    async def test_unset_allowed_renderings_preserves_existing_associations(
        self,
        services: ServiceFactory,
        placeholder_workspace: NodeTypeType,
        create_placeholder: PlaceholderFactory,
        create_rendering: RenderingFactory,
    ) -> None:
        placeholder = await create_placeholder(placeholder_workspace.id)
        rendering = await create_rendering(placeholder_workspace.id)
        await services.placeholder.update(
            placeholder.node.id,
            UpdatePlaceholderInput(allowed_rendering_ids=[rendering.id]),
        )

        await services.placeholder.update(
            placeholder.node.id,
            UpdatePlaceholderInput(allowed_rendering_ids=UNSET),
        )

        assert [
            value.id for value in await services.placeholder.get_allowed_renderings(placeholder.id)
        ] == [rendering.id]

    async def test_rejects_partially_unknown_allowed_rendering_ids_without_replacing_existing(
        self,
        services: ServiceFactory,
        placeholder_workspace: NodeTypeType,
        create_placeholder: PlaceholderFactory,
        create_rendering: RenderingFactory,
    ) -> None:
        placeholder = await create_placeholder(placeholder_workspace.id)
        rendering = await create_rendering(placeholder_workspace.id)
        await services.placeholder.update(
            placeholder.node.id,
            UpdatePlaceholderInput(allowed_rendering_ids=[rendering.id]),
        )

        with pytest.raises(NotFoundError, match="Invalid rendering IDs"):
            await services.placeholder.update(
                placeholder.node.id,
                UpdatePlaceholderInput(allowed_rendering_ids=[rendering.id, uuid4()]),
            )

        assert [
            value.id for value in await services.placeholder.get_allowed_renderings(placeholder.id)
        ] == [rendering.id]

    async def test_returns_empty_for_missing_placeholder(self, services: ServiceFactory) -> None:
        assert await services.placeholder.get_allowed_renderings(uuid4()) == []


class TestDeleteAndCopyPlaceholder:
    async def test_deletes_placeholder_and_returns_false_when_missing(
        self,
        services: ServiceFactory,
        placeholder_workspace: NodeTypeType,
        create_placeholder: PlaceholderFactory,
    ) -> None:
        placeholder = await create_placeholder(placeholder_workspace.id)

        assert await services.placeholder.delete(placeholder.id) is True
        assert await services.placeholder.get_by_id(placeholder.id) is None
        assert await services.nodes.get_by_id(placeholder.node.id) is None
        assert await services.placeholder.delete(placeholder.id) is False

    async def test_copies_placeholder_key_and_allowed_renderings(
        self,
        services: ServiceFactory,
        placeholder_workspace: NodeTypeType,
        create_placeholder: PlaceholderFactory,
        create_rendering: RenderingFactory,
    ) -> None:
        source = await create_placeholder(placeholder_workspace.id)
        rendering = await create_rendering(placeholder_workspace.id)
        await services.placeholder.update(
            source.node.id,
            UpdatePlaceholderInput(allowed_rendering_ids=[rendering.id]),
        )

        copied_node = await services.copy.copy(source.node.id, placeholder_workspace.id)
        copied = await services.placeholder.get_by_node_id(copied_node.id)

        assert copied is not None
        assert copied.id != source.id
        assert copied.node.id != source.node.id
        assert copied.node.name == f"copy-of-{source.node.name}"
        assert copied.key == f"{source.key}-copied"
        assert [
            value.id for value in await services.placeholder.get_allowed_renderings(copied.id)
        ] == [rendering.id]

    async def test_copy_service_requires_a_folder_parent(
        self,
        services: ServiceFactory,
        placeholder_workspace: NodeTypeType,
        create_placeholder: PlaceholderFactory,
        create_rendering: RenderingFactory,
    ) -> None:
        from app.core.CopyableService import CopyContext

        source = await create_placeholder(placeholder_workspace.id)
        rendering = await create_rendering(placeholder_workspace.id)
        rendering_node = await services.nodes.node_repository.get_by_id(rendering.node.id)
        assert rendering_node is not None

        with pytest.raises(ConflictError, match="folder only"):
            await services.placeholder.copy(
                CopyContext(
                    original_node_id=source.node.id,
                    new_node=rendering_node,
                    parent_node_id=rendering_node.id,
                )
            )

        with pytest.raises(ConflictError, match="folder only"):
            await services.placeholder.copy(
                CopyContext(
                    original_node_id=source.node.id,
                    new_node=rendering_node,
                    parent_node_id=uuid4(),
                )
            )

    async def test_copy_service_raises_for_missing_placeholder(
        self,
        services: ServiceFactory,
        placeholder_workspace: NodeTypeType,
    ) -> None:
        from app.core.CopyableService import CopyContext

        parent_node = await services.nodes.node_repository.get_by_id(placeholder_workspace.id)
        assert parent_node is not None

        with pytest.raises(NotFoundError, match="Placeholder not found"):
            await services.placeholder.copy(
                CopyContext(
                    original_node_id=uuid4(),
                    new_node=parent_node,
                    parent_node_id=parent_node.id,
                )
            )
