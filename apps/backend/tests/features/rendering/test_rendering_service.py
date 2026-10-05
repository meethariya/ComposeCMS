from collections.abc import Awaitable, Callable
from uuid import UUID, uuid4

import pytest
from strawberry import UNSET

from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.core.field_types.base import NodeType
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType, UpdateNodeInput
from app.features.placeholder.graphql import PlaceholderType
from app.features.rendering.graphql import (
    CreateRenderingInput,
    RenderingType,
    UpdateRenderingInput,
)
from app.features.templates.graphql import TemplateType
from app.graphql.services import ServiceFactory

RenderingFactory = Callable[[UUID], Awaitable[RenderingType]]
TemplateFactory = Callable[[UUID], Awaitable[TemplateType]]
PlaceholderFactory = Callable[[UUID], Awaitable[PlaceholderType]]


class TestCreateRendering:
    async def test_creates_rendering_node_and_persists_template_references(
        self,
        services: ServiceFactory,
        rendering_workspace: NodeTypeType,
        create_template: TemplateFactory,
        component_name: Callable[..., str],
    ) -> None:
        datasource = await create_template(rendering_workspace.id)
        parameters = await create_template(rendering_workspace.id)
        name = component_name()
        node_name = f"rendering-{uuid4().hex}"

        created = await services.rendering.create(
            CreateRenderingInput(
                node=CreateNodeInput(
                    name=node_name,
                    parent_id=rendering_workspace.id,
                    node_type=NodeType.FOLDER,
                ),
                component_name=name,
                datasource_template_id=datasource.id,
                parameters_template_id=parameters.id,
            )
        )
        persisted = await services.rendering.get_by_id(created.id)

        assert persisted is not None
        assert persisted.id == created.id
        assert persisted.component_name == name
        assert persisted.datasource_template_id == datasource.id
        assert persisted.parameters_template_id == parameters.id
        assert persisted.node.node_type == NodeType.RENDERING
        assert persisted.node.parent_id == rendering_workspace.id
        assert persisted.node.path == f"{rendering_workspace.path}/{node_name}"

    async def test_rejects_duplicate_and_invalid_component_names(
        self,
        services: ServiceFactory,
        rendering_workspace: NodeTypeType,
        create_rendering: RenderingFactory,
    ) -> None:
        existing = await create_rendering(rendering_workspace.id)

        with pytest.raises(ConflictError, match="already taken"):
            await services.rendering.create(
                CreateRenderingInput(
                    node=CreateNodeInput(
                        name=f"duplicate-{uuid4().hex}",
                        parent_id=rendering_workspace.id,
                    ),
                    component_name=existing.component_name,
                )
            )

        with pytest.raises(ValidationError):
            await services.rendering.create(
                CreateRenderingInput(
                    node=CreateNodeInput(
                        name=f"invalid-{uuid4().hex}",
                        parent_id=rendering_workspace.id,
                    ),
                    component_name="Invalid Component!",
                )
            )


class TestGetRendering:
    async def test_gets_renderings_by_ids_nodes_paths_and_component_name(
        self,
        services: ServiceFactory,
        rendering_workspace: NodeTypeType,
        create_rendering: RenderingFactory,
    ) -> None:
        first = await create_rendering(rendering_workspace.id)
        second = await create_rendering(rendering_workspace.id)

        by_id = await services.rendering.get_by_id(first.id)
        by_node_id = await services.rendering.get_by_node_id(first.node.id)
        by_path = await services.rendering.get_by_path(first.node.path)
        by_component_name = await services.rendering.get_by_component_name(first.component_name)

        assert by_id is not None and by_id.id == first.id
        assert by_node_id is not None and by_node_id.id == first.id
        assert by_path is not None and by_path.id == first.id
        assert by_component_name is not None and by_component_name.id == first.id
        assert {
            value.id for value in await services.rendering.get_by_ids([first.id, second.id])
        } == {
            first.id,
            second.id,
        }
        assert {
            value.id
            for value in await services.rendering.get_by_node_ids([first.node.id, second.node.id])
        } == {first.id, second.id}
        assert {
            value.id
            for value in await services.rendering.get_by_paths([first.node.path, second.node.path])
        } == {first.id, second.id}
        assert await services.rendering.get_by_id(uuid4()) is None
        assert await services.rendering.get_by_node_id(uuid4()) is None
        assert await services.rendering.get_by_path(rendering_workspace.path) is None
        assert await services.rendering.get_by_component_name("missing_component") is None
        assert await services.rendering.get_by_ids([]) == []
        assert await services.rendering.get_by_node_ids([]) == []
        assert await services.rendering.get_by_paths([]) == []

    async def test_missing_path_raises_not_found(
        self,
        services: ServiceFactory,
    ) -> None:
        with pytest.raises(NotFoundError, match="Node not found"):
            await services.rendering.get_by_path(f"/missing-{uuid4().hex}")


class TestRenderingPlaceholders:
    async def test_assigns_and_gets_placeholders_by_id_and_node_id(
        self,
        services: ServiceFactory,
        rendering_workspace: NodeTypeType,
        create_rendering: RenderingFactory,
        create_placeholder: PlaceholderFactory,
    ) -> None:
        rendering = await create_rendering(rendering_workspace.id)
        first = await create_placeholder(rendering_workspace.id)
        second = await create_placeholder(rendering_workspace.id)

        updated = await services.rendering.update(
            rendering.node.id,
            UpdateRenderingInput(placeholder_ids=[first.id]),
        )
        assert updated is not None
        assert [
            placeholder.id
            for placeholder in await services.rendering.get_placeholders(rendering.id)
        ] == [first.id]

        await services.rendering.update(
            rendering.node.id,
            UpdateRenderingInput(placeholder_ids=[second.node.id]),
        )
        assert [
            placeholder.id
            for placeholder in await services.rendering.get_placeholders(rendering.id)
        ] == [second.id]
        assert await services.rendering.get_placeholders(uuid4()) == []

    @pytest.mark.parametrize("placeholder_ids", [[], None])
    async def test_clears_placeholder_associations(
        self,
        services: ServiceFactory,
        rendering_workspace: NodeTypeType,
        create_rendering: RenderingFactory,
        create_placeholder: PlaceholderFactory,
        placeholder_ids: list[UUID] | None,
    ) -> None:
        rendering = await create_rendering(rendering_workspace.id)
        placeholder = await create_placeholder(rendering_workspace.id)
        await services.rendering.update(
            rendering.node.id,
            UpdateRenderingInput(placeholder_ids=[placeholder.id]),
        )

        await services.rendering.update(
            rendering.node.id,
            UpdateRenderingInput(placeholder_ids=placeholder_ids),
        )

        assert await services.rendering.get_placeholders(rendering.id) == []

    async def test_unset_placeholder_ids_preserves_associations(
        self,
        services: ServiceFactory,
        rendering_workspace: NodeTypeType,
        create_rendering: RenderingFactory,
        create_placeholder: PlaceholderFactory,
    ) -> None:
        rendering = await create_rendering(rendering_workspace.id)
        placeholder = await create_placeholder(rendering_workspace.id)
        await services.rendering.update(
            rendering.node.id,
            UpdateRenderingInput(placeholder_ids=[placeholder.id]),
        )

        await services.rendering.update(
            rendering.node.id,
            UpdateRenderingInput(placeholder_ids=UNSET),
        )

        assert [value.id for value in await services.rendering.get_placeholders(rendering.id)] == [
            placeholder.id
        ]

    async def test_rejects_partially_unknown_placeholder_ids_without_replacing_existing(
        self,
        services: ServiceFactory,
        rendering_workspace: NodeTypeType,
        create_rendering: RenderingFactory,
        create_placeholder: PlaceholderFactory,
    ) -> None:
        rendering = await create_rendering(rendering_workspace.id)
        placeholder = await create_placeholder(rendering_workspace.id)
        await services.rendering.update(
            rendering.node.id,
            UpdateRenderingInput(placeholder_ids=[placeholder.id]),
        )

        with pytest.raises(NotFoundError, match="Invalid placeholder IDs"):
            await services.rendering.update(
                rendering.node.id,
                UpdateRenderingInput(placeholder_ids=[placeholder.id, uuid4()]),
            )

        assert [value.id for value in await services.rendering.get_placeholders(rendering.id)] == [
            placeholder.id
        ]


class TestUpdateRendering:
    async def test_updates_rendering_and_preserves_unsupplied_fields(
        self,
        services: ServiceFactory,
        rendering_workspace: NodeTypeType,
        create_rendering: RenderingFactory,
        create_template: TemplateFactory,
        create_placeholder: PlaceholderFactory,
        component_name: Callable[..., str],
    ) -> None:
        rendering = await create_rendering(rendering_workspace.id)
        datasource = await create_template(rendering_workspace.id)
        parameters = await create_template(rendering_workspace.id)
        placeholder = await create_placeholder(rendering_workspace.id)
        new_name = f"renamed-{uuid4().hex}"
        new_component_name = component_name("updated_component")

        updated = await services.rendering.update(
            rendering.node.id,
            UpdateRenderingInput(
                node=UpdateNodeInput(name=new_name, display_name="Hero component"),
                component_name=new_component_name,
                datasource_template_id=datasource.id,
                parameters_template_id=parameters.id,
                placeholder_ids=[placeholder.id],
            ),
        )

        assert updated is not None
        assert updated.id == rendering.id
        assert updated.component_name == new_component_name
        assert updated.datasource_template_id == datasource.id
        assert updated.parameters_template_id == parameters.id
        assert updated.node.name == new_name
        assert updated.node.display_name == "Hero component"
        assert updated.node.path == f"{rendering_workspace.path}/{new_name}"
        assert [value.id for value in await services.rendering.get_placeholders(rendering.id)] == [
            placeholder.id
        ]

        unchanged = await services.rendering.update(
            rendering.node.id,
            UpdateRenderingInput(),
        )
        assert unchanged is not None
        assert unchanged.component_name == new_component_name
        assert unchanged.datasource_template_id == datasource.id
        assert unchanged.parameters_template_id == parameters.id
        assert unchanged.node.name == new_name
        assert [value.id for value in await services.rendering.get_placeholders(rendering.id)] == [
            placeholder.id
        ]

    async def test_clears_template_references(
        self,
        services: ServiceFactory,
        rendering_workspace: NodeTypeType,
        create_rendering: RenderingFactory,
        create_template: TemplateFactory,
    ) -> None:
        rendering = await create_rendering(rendering_workspace.id)
        datasource = await create_template(rendering_workspace.id)
        parameters = await create_template(rendering_workspace.id)
        await services.rendering.update(
            rendering.node.id,
            UpdateRenderingInput(
                datasource_template_id=datasource.id,
                parameters_template_id=parameters.id,
            ),
        )

        updated = await services.rendering.update(
            rendering.node.id,
            UpdateRenderingInput(
                datasource_template_id=None,
                parameters_template_id=None,
            ),
        )

        assert updated is not None
        assert updated.datasource_template_id is None
        assert updated.parameters_template_id is None

    async def test_rejects_missing_template_and_missing_rendering(
        self,
        services: ServiceFactory,
        rendering_workspace: NodeTypeType,
        create_rendering: RenderingFactory,
    ) -> None:
        rendering = await create_rendering(rendering_workspace.id)

        with pytest.raises(NotFoundError):
            await services.rendering.update(
                rendering.node.id,
                UpdateRenderingInput(datasource_template_id=uuid4()),
            )

        with pytest.raises(NotFoundError, match="Rendering not found"):
            await services.rendering.update(uuid4(), UpdateRenderingInput())

    async def test_rejects_duplicate_and_invalid_component_names(
        self,
        services: ServiceFactory,
        rendering_workspace: NodeTypeType,
        create_rendering: RenderingFactory,
    ) -> None:
        first = await create_rendering(rendering_workspace.id)
        second = await create_rendering(rendering_workspace.id)

        with pytest.raises(ConflictError, match="already taken"):
            await services.rendering.update(
                second.node.id,
                UpdateRenderingInput(component_name=first.component_name),
            )

        with pytest.raises(ValidationError):
            await services.rendering.update(
                second.node.id,
                UpdateRenderingInput(component_name="Invalid Component!"),
            )


class TestDeleteAndCopyRendering:
    async def test_deletes_rendering_and_returns_false_when_missing(
        self,
        services: ServiceFactory,
        rendering_workspace: NodeTypeType,
        create_rendering: RenderingFactory,
    ) -> None:
        rendering = await create_rendering(rendering_workspace.id)

        assert await services.rendering.delete(rendering.id) is True
        assert await services.rendering.get_by_id(rendering.id) is None
        assert await services.nodes.get_by_id(rendering.node.id) is None
        assert await services.rendering.delete(rendering.id) is False

    async def test_copies_rendering_templates_and_placeholders(
        self,
        services: ServiceFactory,
        rendering_workspace: NodeTypeType,
        create_rendering: RenderingFactory,
        create_template: TemplateFactory,
        create_placeholder: PlaceholderFactory,
    ) -> None:
        source = await create_rendering(rendering_workspace.id)
        datasource = await create_template(rendering_workspace.id)
        parameters = await create_template(rendering_workspace.id)
        placeholder = await create_placeholder(rendering_workspace.id)
        await services.rendering.update(
            source.node.id,
            UpdateRenderingInput(
                datasource_template_id=datasource.id,
                parameters_template_id=parameters.id,
                placeholder_ids=[placeholder.id],
            ),
        )

        copied_node = await services.copy.copy(source.node.id, rendering_workspace.id)
        copied = await services.rendering.get_by_node_id(copied_node.id)

        assert copied is not None
        assert copied.id != source.id
        assert copied.node.id != source.node.id
        assert copied.node.name == f"copy-of-{source.node.name}"
        assert copied.component_name == f"{source.component_name}Copied"
        assert copied.datasource_template_id == datasource.id
        assert copied.parameters_template_id == parameters.id
        assert [value.id for value in await services.rendering.get_placeholders(copied.id)] == [
            placeholder.id
        ]

    async def test_copy_service_rejects_non_folder_or_missing_parent(
        self,
        services: ServiceFactory,
        rendering_workspace: NodeTypeType,
        create_rendering: RenderingFactory,
    ) -> None:
        from app.core.CopyableService import CopyContext

        source = await create_rendering(rendering_workspace.id)
        source_node = await services.nodes.node_repository.get_by_id(source.node.id)
        assert source_node is not None

        with pytest.raises(ConflictError, match="folder only"):
            await services.rendering.copy(
                CopyContext(
                    original_node_id=source.node.id,
                    new_node=source_node,
                    parent_node_id=source.node.id,
                )
            )
        with pytest.raises(ConflictError, match="folder only"):
            await services.rendering.copy(
                CopyContext(
                    original_node_id=source.node.id,
                    new_node=source_node,
                    parent_node_id=uuid4(),
                )
            )

    async def test_copy_service_raises_for_missing_rendering(
        self,
        services: ServiceFactory,
        rendering_workspace: NodeTypeType,
    ) -> None:
        from app.core.CopyableService import CopyContext

        parent_node = await services.nodes.node_repository.get_by_id(rendering_workspace.id)
        assert parent_node is not None

        with pytest.raises(NotFoundError, match="Rendering not found"):
            await services.rendering.copy(
                CopyContext(
                    original_node_id=uuid4(),
                    new_node=parent_node,
                    parent_node_id=parent_node.id,
                )
            )
