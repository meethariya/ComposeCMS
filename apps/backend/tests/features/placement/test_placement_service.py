from uuid import uuid4

import pytest

from app.core.exceptions import NotFoundError, ValidationError
from app.core.field_types.base import NodeType
from app.core.validators import PLACEMENT_SORT_GAP
from app.features.items.graphql import ItemInput
from app.features.layout.graphql import UpdateLayoutInput
from app.features.nodes.graphql import CreateNodeInput
from app.features.placeholder.graphql import CreatePlaceholderInput, UpdatePlaceholderInput
from app.features.placement.graphql import (
    CopyPlacementInput,
    PlacementOrder,
    PlacementPosition,
    UpdatePlacementInput,
)
from app.features.rendering.graphql import CreateRenderingInput, UpdateRenderingInput
from app.graphql.services import ServiceFactory


class TestCreatePlacement:
    async def test_creates_and_persists_placement(
        self,
        services: ServiceFactory,
        placement_context,
        create_placement,
    ) -> None:
        created = await create_placement(
            placement_context.item.id,
            placement_context.rendering.id,
            placement_context.placeholder.key,
            PlacementOrder(position=PlacementPosition.LAST),
        )
        persisted = await services.placements.get_by_id(created.id)

        assert persisted is not None
        assert persisted.id == created.id
        assert persisted.item_id == placement_context.item.id
        assert persisted.rendering_id == placement_context.rendering.id
        assert persisted.placeholder_key == placement_context.placeholder.key
        assert persisted.datasource_id is None
        assert persisted.params is None
        assert persisted.sort_order == PLACEMENT_SORT_GAP

    async def test_accepts_item_and_rendering_node_ids(
        self,
        placement_context,
        create_placement,
    ) -> None:
        created = await create_placement(
            placement_context.item.node.id,
            placement_context.rendering.node.id,
            placement_context.placeholder.key,
            PlacementOrder(position=PlacementPosition.LAST),
        )

        assert created.item_id == placement_context.item.id
        assert created.rendering_id == placement_context.rendering.id

    async def test_rejects_missing_item_rendering_and_placeholder(
        self,
        placement_context,
        create_placement,
    ) -> None:
        order = PlacementOrder(position=PlacementPosition.LAST)

        with pytest.raises(NotFoundError, match="Item not found"):
            await create_placement(
                uuid4(),
                placement_context.rendering.id,
                placement_context.placeholder.key,
                order,
            )
        with pytest.raises(NotFoundError, match="Rendering not found"):
            await create_placement(
                placement_context.item.id,
                uuid4(),
                placement_context.placeholder.key,
                order,
            )
        with pytest.raises(NotFoundError, match="Placeholder not found"):
            await create_placement(
                placement_context.item.id,
                placement_context.rendering.id,
                "missing_placeholder",
                order,
            )

    async def test_rejects_placeholder_not_in_the_items_layout(
        self,
        services: ServiceFactory,
        placement_context,
        placement_workspace,
        component_name,
        create_placement,
    ) -> None:
        other_placeholder = await services.placeholder.create(
            CreatePlaceholderInput(
                node=CreateNodeInput(
                    name=f"other-placeholder-{uuid4().hex}",
                    parent_id=placement_workspace.id,
                    node_type=NodeType.PLACEHOLDER,
                ),
                key=f"other_placeholder_{uuid4().hex}",
            )
        )

        with pytest.raises(ValidationError, match="not part of"):
            await create_placement(
                placement_context.item.id,
                placement_context.rendering.id,
                other_placeholder.key,
                PlacementOrder(position=PlacementPosition.LAST),
            )

    async def test_rejects_rendering_not_allowed_by_placeholder(
        self,
        services: ServiceFactory,
        placement_context,
        placement_workspace,
        component_name,
        create_placement,
    ) -> None:
        rendering = await services.rendering.create(
            CreateRenderingInput(
                node=CreateNodeInput(
                    name=f"rendering-{uuid4().hex}",
                    parent_id=placement_workspace.id,
                ),
                component_name=component_name().replace("test_component", "disallowed_component"),
            )
        )
        await services.placeholder.update(
            placement_context.placeholder.node.id,
            UpdatePlaceholderInput(allowed_rendering_ids=[placement_context.rendering.id]),
        )

        with pytest.raises(ValidationError, match="is not allowed"):
            await create_placement(
                placement_context.item.id,
                rendering.id,
                placement_context.placeholder.key,
                PlacementOrder(position=PlacementPosition.LAST),
            )

    async def test_calculates_first_last_and_after_order(
        self,
        services: ServiceFactory,
        placement_context,
        create_placement,
    ) -> None:
        first = await create_placement(
            placement_context.item.id,
            placement_context.rendering.id,
            placement_context.placeholder.key,
            PlacementOrder(position=PlacementPosition.FIRST),
        )
        last = await create_placement(
            placement_context.item.id,
            placement_context.rendering.id,
            placement_context.placeholder.key,
            PlacementOrder(position=PlacementPosition.LAST),
        )
        after_first = await create_placement(
            placement_context.item.id,
            placement_context.rendering.id,
            placement_context.placeholder.key,
            PlacementOrder(
                position=PlacementPosition.AFTER,
                anchor_placement=first.id,
            ),
        )

        assert first.sort_order == PLACEMENT_SORT_GAP
        assert after_first.sort_order == first.sort_order + PLACEMENT_SORT_GAP // 2
        assert last.sort_order > after_first.sort_order
        placements = await services.placements.get_by_item_id_and_placeholder(
            placement_context.item.id, placement_context.placeholder.key
        )
        assert [placement.id for placement in placements] == [
            first.id,
            after_first.id,
            last.id,
        ]

    async def test_requires_a_layout_for_root_placeholder(
        self,
        services: ServiceFactory,
        placement_context,
        placement_workspace,
        component_name,
        create_placement,
    ) -> None:
        template = await services.templates.create(
            CreateNodeInput(
                name=f"template-without-layout-{uuid4().hex}",
                parent_id=placement_workspace.id,
                node_type=NodeType.TEMPLATE,
            )
        )
        item = await services.items.create(
            ItemInput(
                node=CreateNodeInput(
                    name=f"item-without-layout-{uuid4().hex}",
                    parent_id=placement_workspace.id,
                    node_type=NodeType.ITEM,
                ),
                template_id=template.id,
            )
        )

        with pytest.raises(ValidationError, match="does not have a layout"):
            await create_placement(
                item.id,
                placement_context.rendering.id,
                placement_context.placeholder.key,
                PlacementOrder(position=PlacementPosition.LAST),
            )

    async def test_validates_datasource_requirement_and_template(
        self,
        services: ServiceFactory,
        placement_context,
        create_item,
        create_placement,
    ) -> None:
        await services.rendering.update(
            placement_context.rendering.node.id,
            UpdateRenderingInput(datasource_template_id=placement_context.template.id),
        )
        with pytest.raises(ValidationError, match="requires a datasource"):
            await create_placement(
                placement_context.item.id,
                placement_context.rendering.id,
                placement_context.placeholder.key,
                PlacementOrder(position=PlacementPosition.LAST),
            )

        datasource = await create_item(placement_context.template.id)
        created = await create_placement(
            placement_context.item.id,
            placement_context.rendering.id,
            placement_context.placeholder.key,
            PlacementOrder(position=PlacementPosition.LAST),
            datasource_id=datasource.node.id,
        )
        assert created.datasource_id == datasource.id

    async def test_rejects_datasource_when_rendering_has_no_datasource_template(
        self,
        placement_context,
        create_placement,
    ) -> None:
        with pytest.raises(ValidationError, match="No datasource template"):
            await create_placement(
                placement_context.item.id,
                placement_context.rendering.id,
                placement_context.placeholder.key,
                PlacementOrder(position=PlacementPosition.LAST),
                datasource_id=uuid4(),
            )


class TestGetPlacement:
    async def test_gets_placement_by_id_and_returns_none_when_missing(
        self,
        services: ServiceFactory,
        placement_context,
        create_placement,
    ) -> None:
        placement = await create_placement(
            placement_context.item.id,
            placement_context.rendering.id,
            placement_context.placeholder.key,
            PlacementOrder(position=PlacementPosition.LAST),
        )

        result = await services.placements.get_by_id(placement.id)

        assert result is not None
        assert result.id == placement.id
        assert await services.placements.get_by_id(uuid4()) is None

    async def test_gets_placements_by_item_and_by_placeholder(
        self,
        services: ServiceFactory,
        placement_context,
        create_placement,
    ) -> None:
        first = await create_placement(
            placement_context.item.id,
            placement_context.rendering.id,
            placement_context.placeholder.key,
            PlacementOrder(position=PlacementPosition.FIRST),
        )
        other_placeholder = await services.placeholder.create(
            CreatePlaceholderInput(
                node=CreateNodeInput(
                    name=f"other-placeholder-{uuid4().hex}",
                    parent_id=placement_context.placeholder.node.parent_id,
                    node_type=NodeType.PLACEHOLDER,
                ),
                key=f"other_placeholder_{uuid4().hex}",
            )
        )
        await services.layout.update(
            placement_context.layout.node_id,
            UpdateLayoutInput(
                placeholder_ids=[placement_context.placeholder.id, other_placeholder.id]
            ),
        )
        second = await create_placement(
            placement_context.item.id,
            placement_context.rendering.id,
            other_placeholder.key,
            PlacementOrder(position=PlacementPosition.LAST),
        )

        all_for_item = await services.placements.get_by_item_id(placement_context.item.id)
        by_placeholder = await services.placements.get_by_item_id_and_placeholder(
            placement_context.item.id, placement_context.placeholder.key
        )
        assert {placement.id for placement in all_for_item} == {first.id, second.id}
        assert [placement.id for placement in by_placeholder] == [first.id]
        assert await services.placements.get_by_item_id(uuid4()) == []
        assert (
            await services.placements.get_by_item_id_and_placeholder(
                uuid4(), placement_context.placeholder.key
            )
            == []
        )


class TestUpdatePlacement:
    async def test_updates_rendering_and_order(
        self,
        services: ServiceFactory,
        placement_context,
        placement_workspace,
        component_name,
        create_placement,
    ) -> None:
        placement = await create_placement(
            placement_context.item.id,
            placement_context.rendering.id,
            placement_context.placeholder.key,
            PlacementOrder(position=PlacementPosition.LAST),
        )
        rendering = await services.rendering.create(
            CreateRenderingInput(
                node=CreateNodeInput(
                    name=f"updated-rendering-{uuid4().hex}",
                    parent_id=placement_workspace.id,
                ),
                component_name=component_name().replace("test_component", "updated_component"),
            )
        )

        updated = await services.placements.update(
            placement.id,
            UpdatePlacementInput(
                rendering_id=rendering.id,
                order=PlacementOrder(position=PlacementPosition.FIRST),
            ),
        )

        assert updated.id == placement.id
        assert updated.rendering_id == rendering.id
        assert updated.sort_order == PLACEMENT_SORT_GAP

    async def test_moves_placement_to_another_item_with_placeholder_and_order(
        self,
        services: ServiceFactory,
        placement_context,
        create_item,
        create_placement,
    ) -> None:
        placement = await create_placement(
            placement_context.item.id,
            placement_context.rendering.id,
            placement_context.placeholder.key,
            PlacementOrder(position=PlacementPosition.LAST),
        )
        target_item = await create_item(placement_context.template.id)

        with pytest.raises(ValidationError, match="Placeholder key and order is required"):
            await services.placements.update(
                placement.id,
                UpdatePlacementInput(item_id=target_item.id),
            )

        updated = await services.placements.update(
            placement.id,
            UpdatePlacementInput(
                item_id=target_item.id,
                placeholder_key=placement_context.placeholder.key,
                order=PlacementOrder(position=PlacementPosition.FIRST),
            ),
        )
        assert updated.item_id == target_item.id
        assert updated.placeholder_key == placement_context.placeholder.key

    async def test_requires_order_when_changing_placeholder(
        self,
        services: ServiceFactory,
        placement_context,
        create_placement,
    ) -> None:
        placement = await create_placement(
            placement_context.item.id,
            placement_context.rendering.id,
            placement_context.placeholder.key,
            PlacementOrder(position=PlacementPosition.LAST),
        )

        with pytest.raises(ValidationError, match="Order is required"):
            await services.placements.update(
                placement.id,
                UpdatePlacementInput(placeholder_key=f"missing_{uuid4().hex}"),
            )

    async def test_raises_not_found_for_missing_placement(self, services: ServiceFactory) -> None:
        with pytest.raises(NotFoundError, match="Placement not found"):
            await services.placements.update(uuid4(), UpdatePlacementInput())


class TestCopyPlacement:
    async def test_copies_placement_to_requested_item_and_placeholder_order(
        self,
        services: ServiceFactory,
        placement_context,
        create_item,
        create_placement,
    ) -> None:
        source = await create_placement(
            placement_context.item.id,
            placement_context.rendering.id,
            placement_context.placeholder.key,
            PlacementOrder(position=PlacementPosition.LAST),
        )
        target_item = await create_item(placement_context.template.id)

        copied = await services.placements.copy(
            source.id,
            CopyPlacementInput(
                item_id=target_item.id,
                placeholder_key=placement_context.placeholder.key,
                order=PlacementOrder(position=PlacementPosition.FIRST),
            ),
        )

        assert copied.id != source.id
        assert copied.item_id == target_item.id
        assert copied.rendering_id == source.rendering_id
        assert copied.placeholder_key == source.placeholder_key
        assert copied.sort_order == PLACEMENT_SORT_GAP

    async def test_raises_not_found_when_copy_source_is_missing(
        self,
        services: ServiceFactory,
        placement_context,
    ) -> None:
        with pytest.raises(NotFoundError, match="Placement not found"):
            await services.placements.copy(
                uuid4(),
                CopyPlacementInput(
                    item_id=placement_context.item.id,
                    placeholder_key=placement_context.placeholder.key,
                    order=PlacementOrder(position=PlacementPosition.LAST),
                ),
            )


class TestDeletePlacement:
    async def test_deletes_existing_placement_and_returns_false_when_missing(
        self,
        services: ServiceFactory,
        placement_context,
        create_placement,
    ) -> None:
        placement = await create_placement(
            placement_context.item.id,
            placement_context.rendering.id,
            placement_context.placeholder.key,
            PlacementOrder(position=PlacementPosition.LAST),
        )

        assert await services.placements.delete(placement.id) is True
        assert await services.placements.get_by_id(placement.id) is None
        assert await services.placements.delete(placement.id) is False
