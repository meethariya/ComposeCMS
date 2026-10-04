from collections.abc import Awaitable, Callable
from uuid import UUID, uuid4

import pytest
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.core.field_types.base import NodeType
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType, UpdateNodeInput
from app.graphql.services import ServiceFactory

FolderFactory = Callable[[UUID], Awaitable[NodeTypeType]]


class TestCreateNode:
    async def test_creates_folder_with_expected_defaults(
        self,
        services: ServiceFactory,
        node_workspace: NodeTypeType,
    ) -> None:
        name = f"created-{uuid4().hex}"

        created = await services.nodes.create(
            CreateNodeInput(name=name, parent_id=node_workspace.id)
        )

        assert created.name == name
        assert created.display_name == name
        assert created.path == f"{node_workspace.path}/{name}"
        assert created.parent_id == node_workspace.id
        assert created.node_type == NodeType.FOLDER
        assert created.description is None
        assert created.has_children is False

    async def test_rejects_invalid_folder_name(
        self,
        services: ServiceFactory,
        node_workspace: NodeTypeType,
    ) -> None:
        with pytest.raises(ValidationError):
            await services.nodes.create(
                CreateNodeInput(name="not a valid name", parent_id=node_workspace.id)
            )

    async def test_rejects_duplicate_sibling_name(
        self,
        services: ServiceFactory,
        create_folder: FolderFactory,
        node_workspace: NodeTypeType,
    ) -> None:
        existing = await create_folder(node_workspace.id)

        with pytest.raises(IntegrityError):
            await services.nodes.create(
                CreateNodeInput(
                    name=existing.name,
                    parent_id=node_workspace.id,
                    node_type=NodeType.FOLDER,
                )
            )


class TestGetNode:
    async def test_get_by_id_returns_node_and_child_state(
        self,
        services: ServiceFactory,
        create_folder: FolderFactory,
        node_workspace: NodeTypeType,
    ) -> None:
        folder = await create_folder(node_workspace.id)
        await create_folder(folder.id)

        result = await services.nodes.get_by_id(folder.id)

        assert result is not None
        assert result.id == folder.id
        assert result.has_children is True

    async def test_get_by_id_returns_none_for_missing_node(
        self,
        services: ServiceFactory,
    ) -> None:
        assert await services.nodes.get_by_id(uuid4()) is None

    async def test_get_all_by_ids_returns_matching_nodes(
        self,
        services: ServiceFactory,
        create_folder: FolderFactory,
        node_workspace: NodeTypeType,
    ) -> None:
        folder = await create_folder(node_workspace.id)

        result = await services.nodes.get_all_by_ids([folder.id, uuid4()])

        assert [node.id for node in result] == [folder.id]

    async def test_get_all_by_paths_returns_matching_nodes(
        self,
        services: ServiceFactory,
        create_folder: FolderFactory,
        node_workspace: NodeTypeType,
    ) -> None:
        folder = await create_folder(node_workspace.id)

        result = await services.nodes.get_all_by_paths([folder.path, "/missing-path"])

        assert [node.id for node in result] == [folder.id]

    async def test_get_by_path_returns_node(
        self,
        services: ServiceFactory,
        create_folder: FolderFactory,
        node_workspace: NodeTypeType,
    ) -> None:
        folder = await create_folder(node_workspace.id)

        result = await services.nodes.get_by_path(folder.path)

        assert result is not None
        assert result.id == folder.id

    async def test_get_by_path_returns_none_for_missing_path(
        self,
        services: ServiceFactory,
    ) -> None:
        assert await services.nodes.get_by_path(f"/missing-{uuid4().hex}") is None

    async def test_get_children_returns_children_in_sort_order(
        self,
        services: ServiceFactory,
        create_folder: FolderFactory,
        node_workspace: NodeTypeType,
    ) -> None:
        later = await create_folder(node_workspace.id)
        earlier = await create_folder(node_workspace.id)
        await services.nodes.update(later.id, UpdateNodeInput(sort_order=20))
        await services.nodes.update(earlier.id, UpdateNodeInput(sort_order=10))

        result = await services.nodes.get_children(node_workspace.id)

        assert [node.id for node in result] == [earlier.id, later.id]


class TestUpdateNode:
    async def test_updates_folder_and_descendant_paths(
        self,
        services: ServiceFactory,
        create_folder: FolderFactory,
        node_workspace: NodeTypeType,
    ) -> None:
        folder = await create_folder(node_workspace.id)
        child = await create_folder(folder.id)
        new_name = f"renamed-{uuid4().hex}"

        updated = await services.nodes.update(
            folder.id,
            UpdateNodeInput(
                name=new_name,
                display_name="Friendly folder",
                description="Updated for a test",
                sort_order=12,
            ),
        )

        assert updated is not None
        assert updated.name == new_name
        assert updated.display_name == "Friendly folder"
        assert updated.description == "Updated for a test"
        assert updated.sort_order == 12
        assert updated.path == f"{node_workspace.path}/{new_name}"
        assert updated.has_children is True
        assert await services.nodes.get_by_path(f"{updated.path}/{child.name}") is not None

    async def test_returns_none_for_missing_node(
        self,
        services: ServiceFactory,
    ) -> None:
        assert await services.nodes.update(uuid4(), UpdateNodeInput(display_name="Missing")) is None

    async def test_rejects_invalid_name(
        self,
        services: ServiceFactory,
        create_folder: FolderFactory,
        node_workspace: NodeTypeType,
    ) -> None:
        folder = await create_folder(node_workspace.id)

        with pytest.raises(ValidationError):
            await services.nodes.update(folder.id, UpdateNodeInput(name="invalid name"))

    async def test_rejects_name_already_used_by_sibling(
        self,
        services: ServiceFactory,
        create_folder: FolderFactory,
        node_workspace: NodeTypeType,
    ) -> None:
        first = await create_folder(node_workspace.id)
        second = await create_folder(node_workspace.id)

        with pytest.raises(ConflictError):
            await services.nodes.update(second.id, UpdateNodeInput(name=first.name))


class TestDeleteNode:
    async def test_deletes_folder_and_descendants(
        self,
        services: ServiceFactory,
        create_folder: FolderFactory,
        node_workspace: NodeTypeType,
    ) -> None:
        folder = await create_folder(node_workspace.id)
        child = await create_folder(folder.id)

        assert await services.nodes.delete(folder.id) is True
        assert await services.nodes.get_by_id(folder.id) is None
        assert await services.nodes.get_by_id(child.id) is None

    async def test_returns_false_for_missing_node(
        self,
        services: ServiceFactory,
    ) -> None:
        assert await services.nodes.delete(uuid4()) is False


class TestMoveNode:
    async def test_moves_folder_and_updates_descendant_paths(
        self,
        services: ServiceFactory,
        create_folder: FolderFactory,
        node_workspace: NodeTypeType,
    ) -> None:
        old_parent = await create_folder(node_workspace.id)
        new_parent = await create_folder(node_workspace.id)
        folder = await create_folder(old_parent.id)
        child = await create_folder(folder.id)

        moved = await services.nodes.move(folder.id, new_parent.id)

        assert moved.parent_id == new_parent.id
        assert moved.path == f"{new_parent.path}/{folder.name}"
        assert await services.nodes.get_by_path(f"{moved.path}/{child.name}") is not None

    async def test_rejects_moving_node_under_itself(
        self,
        services: ServiceFactory,
        create_folder: FolderFactory,
        node_workspace: NodeTypeType,
    ) -> None:
        folder = await create_folder(node_workspace.id)

        with pytest.raises(ConflictError):
            await services.nodes.move(folder.id, folder.id)

    async def test_rejects_moving_folder_into_its_descendant(
        self,
        services: ServiceFactory,
        create_folder: FolderFactory,
        node_workspace: NodeTypeType,
    ) -> None:
        folder = await create_folder(node_workspace.id)
        child = await create_folder(folder.id)

        with pytest.raises(ConflictError):
            await services.nodes.move(folder.id, child.id)

    async def test_raises_not_found_for_missing_node_or_parent(
        self,
        services: ServiceFactory,
        create_folder: FolderFactory,
        node_workspace: NodeTypeType,
    ) -> None:
        folder = await create_folder(node_workspace.id)

        with pytest.raises(NotFoundError):
            await services.nodes.move(uuid4(), node_workspace.id)

        with pytest.raises(NotFoundError):
            await services.nodes.move(folder.id, uuid4())


class TestCopyFolder:
    async def test_copies_folder_subtree_with_unique_names(
        self,
        services: ServiceFactory,
        create_folder: FolderFactory,
        node_workspace: NodeTypeType,
    ) -> None:
        source = await create_folder(node_workspace.id)
        child = await create_folder(source.id)

        copied = await services.copy.copy(source.id, node_workspace.id)

        assert copied.id != source.id
        assert copied.name == f"copy-of-{source.name}"
        assert copied.node_type == NodeType.FOLDER
        copied_child = await services.nodes.get_by_path(f"{copied.path}/{child.name}")
        assert copied_child is not None
        assert copied_child.id != child.id
        assert copied_child.node_type == NodeType.FOLDER

    async def test_rejects_copy_under_source_descendant(
        self,
        services: ServiceFactory,
        create_folder: FolderFactory,
        node_workspace: NodeTypeType,
    ) -> None:
        source = await create_folder(node_workspace.id)
        child = await create_folder(source.id)

        with pytest.raises(ConflictError):
            await services.copy.copy(source.id, child.id)

    async def test_raises_not_found_for_missing_source_or_parent(
        self,
        services: ServiceFactory,
        create_folder: FolderFactory,
        node_workspace: NodeTypeType,
    ) -> None:
        source = await create_folder(node_workspace.id)

        with pytest.raises(NotFoundError):
            await services.copy.copy(uuid4(), node_workspace.id)

        with pytest.raises(NotFoundError):
            await services.copy.copy(source.id, uuid4())

    async def test_rejects_copy_of_node_to_itself(
        self,
        services: ServiceFactory,
        create_folder: FolderFactory,
        node_workspace: NodeTypeType,
    ) -> None:
        folder = await create_folder(node_workspace.id)

        with pytest.raises(ValidationError):
            await services.copy.copy(folder.id, folder.id)
