from collections.abc import Awaitable, Callable
from uuid import UUID, uuid4

import pytest

from app.core.exceptions import ConflictError, NotFoundError
from app.core.field_types.base import NodeType
from app.features.layout.graphql import CreateLayoutInput, LayoutType, UpdateLayoutInput
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType, UpdateNodeInput
from app.features.placeholder.graphql import PlaceholderType
from app.graphql.services import ServiceFactory

LayoutFactory = Callable[[UUID], Awaitable[LayoutType]]
PlaceholderFactory = Callable[[UUID], Awaitable[PlaceholderType]]


class TestCreateLayout:
    async def test_creates_layout_node_and_persists_layout(
        self,
        services: ServiceFactory,
        layout_workspace: NodeTypeType,
    ) -> None:
        name = f"layout-{uuid4().hex}"

        created = await services.layout.create(
            CreateLayoutInput(
                node=CreateNodeInput(
                    name=name, parent_id=layout_workspace.id, display_name="Main layout"
                )
            )
        )
        persisted = await services.layout.get_by_id(created.id)

        assert persisted is not None
        assert persisted.id == created.id
        assert persisted.node_id == created.node.id
        assert persisted.node.name == name
        assert persisted.node.display_name == "Main layout"
        assert persisted.node.node_type == NodeType.LAYOUT
        assert persisted.node.parent_id == layout_workspace.id
        assert persisted.placeholders == []

    async def test_rejects_layout_under_non_folder_parent(
        self,
        services: ServiceFactory,
        layout_workspace: NodeTypeType,
        create_layout: LayoutFactory,
    ) -> None:
        layout = await create_layout(layout_workspace.id)

        with pytest.raises(ConflictError):
            await services.layout.create(
                CreateLayoutInput(
                    node=CreateNodeInput(name=f"nested-{uuid4().hex}", parent_id=layout.node.id)
                )
            )


class TestGetLayout:
    async def test_gets_layout_by_id_node_id_and_path(
        self,
        services: ServiceFactory,
        layout_workspace: NodeTypeType,
        create_layout: LayoutFactory,
    ) -> None:
        layout = await create_layout(layout_workspace.id)

        by_id = await services.layout.get_by_id(layout.id)
        by_node_id = await services.layout.get_by_node_id(layout.node.id)
        by_path = await services.layout.get_by_path(layout.node.path)

        assert by_id is not None and by_id.id == layout.id
        assert by_node_id is not None and by_node_id.id == layout.id
        assert by_path is not None and by_path.id == layout.id

    async def test_missing_id_returns_none_and_missing_node_id_returns_none(
        self, services: ServiceFactory
    ) -> None:
        assert await services.layout.get_by_id(uuid4()) is None
        assert await services.layout.get_by_node_id(uuid4()) is None

    async def test_path_lookup_distinguishes_missing_node_from_non_layout_node(
        self,
        services: ServiceFactory,
        layout_workspace: NodeTypeType,
    ) -> None:
        with pytest.raises(NotFoundError):
            await services.layout.get_by_path(f"/missing-{uuid4().hex}")

        assert await services.layout.get_by_path(layout_workspace.path) is None

    async def test_gets_matching_layouts_by_ids_node_ids_and_paths(
        self,
        services: ServiceFactory,
        layout_workspace: NodeTypeType,
        create_layout: LayoutFactory,
    ) -> None:
        first = await create_layout(layout_workspace.id)
        second = await create_layout(layout_workspace.id)

        by_ids = await services.layout.get_by_ids([second.id, uuid4(), first.id])
        by_node_ids = await services.layout.get_by_node_ids(
            [second.node.id, uuid4(), first.node.id]
        )
        by_paths = await services.layout.get_by_paths(
            [first.node.path, f"/missing-{uuid4().hex}", second.node.path]
        )

        assert [layout.id for layout in by_ids] == [second.id, first.id]
        assert [layout.id for layout in by_node_ids] == [second.id, first.id]
        assert {layout.id for layout in by_paths} == {first.id, second.id}


class TestPlaceholderRepositoryLookupOrder:
    async def test_returns_placeholders_in_requested_id_order(
        self,
        services: ServiceFactory,
        layout_workspace: NodeTypeType,
        create_placeholder: PlaceholderFactory,
    ) -> None:
        first = await create_placeholder(layout_workspace.id)
        second = await create_placeholder(layout_workspace.id)
        missing_id = uuid4()
        repository = services.placeholder.placeholder_repository

        by_ids = await repository.get_by_ids([second.id, missing_id, first.id])
        by_node_ids = await repository.get_by_node_ids(
            [second.node.id, missing_id, first.node.id]
        )

        assert [placeholder.id for placeholder in by_ids] == [second.id, first.id]
        assert [placeholder.id for placeholder in by_node_ids] == [second.id, first.id]


class TestUpdateLayout:
    async def test_updates_node_details_and_preserves_placeholders_when_unspecified(
        self,
        services: ServiceFactory,
        layout_workspace: NodeTypeType,
        create_layout: LayoutFactory,
        create_placeholder: PlaceholderFactory,
    ) -> None:
        layout = await create_layout(layout_workspace.id)
        placeholder = await create_placeholder(layout_workspace.id)
        await services.layout.update(
            layout.node.id, UpdateLayoutInput(placeholder_ids=[placeholder.id])
        )
        renamed = f"renamed-{uuid4().hex}"

        updated = await services.layout.update(
            layout.node.id,
            UpdateLayoutInput(node=UpdateNodeInput(name=renamed, display_name="Updated layout")),
        )

        assert updated is not None
        assert updated.node.name == renamed
        assert updated.node.display_name == "Updated layout"
        assert [item.id for item in updated.placeholders] == [placeholder.id]

    async def test_replaces_placeholders_accepting_placeholder_ids_or_node_ids(
        self,
        services: ServiceFactory,
        layout_workspace: NodeTypeType,
        create_layout: LayoutFactory,
        create_placeholder: PlaceholderFactory,
    ) -> None:
        layout = await create_layout(layout_workspace.id)
        first = await create_placeholder(layout_workspace.id)
        second = await create_placeholder(layout_workspace.id)

        updated = await services.layout.update(
            layout.node.id,
            UpdateLayoutInput(placeholder_ids=[second.node.id, first.node.id]),
        )

        assert updated is not None
        assert [item.id for item in updated.placeholders] == [second.id, first.id]

    async def test_empty_and_null_placeholder_lists_clear_membership(
        self,
        services: ServiceFactory,
        layout_workspace: NodeTypeType,
        create_layout: LayoutFactory,
        create_placeholder: PlaceholderFactory,
    ) -> None:
        layout = await create_layout(layout_workspace.id)
        placeholder = await create_placeholder(layout_workspace.id)
        await services.layout.update(
            layout.node.id, UpdateLayoutInput(placeholder_ids=[placeholder.id])
        )

        cleared = await services.layout.update(
            layout.node.id, UpdateLayoutInput(placeholder_ids=[])
        )
        assert cleared is not None and cleared.placeholders == []

        await services.layout.update(
            layout.node.id, UpdateLayoutInput(placeholder_ids=[placeholder.id])
        )
        cleared_with_null = await services.layout.update(
            layout.node.id, UpdateLayoutInput(placeholder_ids=None)
        )
        assert cleared_with_null is not None and cleared_with_null.placeholders == []

    async def test_rejects_unknown_placeholder_and_missing_layout(
        self,
        services: ServiceFactory,
        layout_workspace: NodeTypeType,
        create_layout: LayoutFactory,
    ) -> None:
        layout = await create_layout(layout_workspace.id)

        with pytest.raises(NotFoundError, match="Invalid placeholder IDs"):
            await services.layout.update(
                layout.node.id, UpdateLayoutInput(placeholder_ids=[uuid4()])
            )
        with pytest.raises(NotFoundError, match="Layout not found"):
            await services.layout.update(uuid4(), UpdateLayoutInput())


class TestDeleteLayout:
    async def test_deletes_layout_and_node_and_returns_false_for_missing(
        self,
        services: ServiceFactory,
        layout_workspace: NodeTypeType,
        create_layout: LayoutFactory,
    ) -> None:
        layout = await create_layout(layout_workspace.id)

        assert await services.layout.delete(layout.id) is True
        assert await services.layout.get_by_id(layout.id) is None
        assert await services.nodes.get_by_id(layout.node.id) is None
        assert await services.layout.delete(layout.id) is False


class TestCopyLayout:
    async def test_copies_layout_and_keeps_ordered_placeholder_membership(
        self,
        services: ServiceFactory,
        layout_workspace: NodeTypeType,
        create_layout: LayoutFactory,
        create_placeholder: PlaceholderFactory,
    ) -> None:
        source = await create_layout(layout_workspace.id)
        first = await create_placeholder(layout_workspace.id)
        second = await create_placeholder(layout_workspace.id)
        await services.layout.update(
            source.node.id,
            UpdateLayoutInput(placeholder_ids=[second.id, first.id]),
        )

        copied_node = await services.copy.copy(source.node.id, layout_workspace.id)
        copied = await services.layout.get_by_node_id(copied_node.id)
        persisted_source = await services.layout.get_by_id(source.id)

        assert copied is not None
        assert persisted_source is not None
        assert copied.id != source.id
        assert copied.node.id != source.node.id
        assert copied.node.name == f"copy-of-{source.node.name}"
        assert [item.id for item in copied.placeholders] == [second.id, first.id]
        assert [item.id for item in persisted_source.placeholders] == [second.id, first.id]

    async def test_rejects_copy_into_non_folder_parent(
        self,
        services: ServiceFactory,
        layout_workspace: NodeTypeType,
        create_layout: LayoutFactory,
    ) -> None:
        source = await create_layout(layout_workspace.id)
        non_folder_parent = await services.nodes.create(
            CreateNodeInput(
                name=f"template-{uuid4().hex}",
                parent_id=layout_workspace.id,
                node_type=NodeType.TEMPLATE,
            )
        )

        with pytest.raises(ConflictError):
            await services.copy.copy(source.node.id, non_folder_parent.id)
