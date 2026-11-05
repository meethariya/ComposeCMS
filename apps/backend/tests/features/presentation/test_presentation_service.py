from uuid import uuid4

import pytest

from app.core.exceptions import NotFoundError
from app.features.rendering.graphql import UpdateRenderingInput
from app.features.templates.graphql import UpdateTemplateInput
from app.graphql.services import ServiceFactory


class TestGetPresentationByItemId:
    async def test_missing_item_raises_not_found(self, services: ServiceFactory) -> None:
        with pytest.raises(NotFoundError, match="Item not found"):
            await services.presentation.get_by_item_id(uuid4())

    async def test_item_without_effective_layout_has_no_presentation(
        self,
        services: ServiceFactory,
        create_template,
        create_item,
    ) -> None:
        template = await create_template()
        item = await create_item(template.id)

        assert await services.presentation.get_by_item_id(item.id) is None

    async def test_layout_without_placeholders_has_empty_presentation(
        self,
        services: ServiceFactory,
        create_template,
        create_item,
        create_layout,
    ) -> None:
        layout = await create_layout([])
        template = await create_template()
        await services.templates.update(template.id, UpdateTemplateInput(layout_id=layout.id))
        item = await create_item(template.id)

        result = await services.presentation.get_by_item_id(item.id)

        assert result is not None
        assert result.placeholders == []

    async def test_builds_root_and_nested_placements_with_datasource(
        self,
        services: ServiceFactory,
        presentation_context,
        create_placeholder,
        create_rendering,
        create_item,
        create_placement,
    ) -> None:
        context = presentation_context
        child_placeholder = await create_placeholder(f"child_{uuid4().hex}")
        grandchild_placeholder = await create_placeholder(f"grandchild_{uuid4().hex}")
        configured_rendering = await services.rendering.update(
            context.rendering.node_id,
            UpdateRenderingInput(
                datasource_template_id=context.template.id,
                placeholder_ids=[child_placeholder.id],
            ),
        )
        assert configured_rendering is not None
        child_rendering = await create_rendering(placeholders=[grandchild_placeholder])
        unconfigured_rendering = await create_rendering()
        datasource = await create_item(context.template.id)

        root_placement = await create_placement(
            context.item.id,
            configured_rendering.id,
            context.placeholder.key,
            datasource_id=datasource.id,
        )
        second_root_placement = await create_placement(
            context.item.id,
            unconfigured_rendering.id,
            context.placeholder.key,
        )
        child_key = f"{child_placeholder.key}##{root_placement.id}"
        child_placement = await create_placement(
            context.item.id,
            child_rendering.id,
            child_key,
        )
        grandchild_key = f"{grandchild_placeholder.key}##{child_placement.id}"

        result = await services.presentation.get_by_item_id(context.item.id)

        assert result is not None
        assert len(result.placeholders) == 1
        root = result.placeholders[0]
        assert (root.id, root.key) == (context.placeholder.id, context.placeholder.key)
        assert [placement.id for placement in root.placements] == [
            root_placement.id,
            second_root_placement.id,
        ]

        composed_root = root.placements[0]
        assert composed_root.params is None
        assert composed_root.rendering.id == configured_rendering.id
        assert composed_root.rendering.node_id == configured_rendering.node_id
        assert composed_root.rendering.component_name == configured_rendering.component_name
        assert composed_root.rendering.datasource_template_id == context.template.id
        assert composed_root.rendering.parameters_template_id is None
        assert composed_root.datasource is not None
        assert composed_root.datasource.id == datasource.id
        assert composed_root.datasource.node_id == datasource.node.id
        assert composed_root.datasource.display_name == datasource.node.display_name
        assert composed_root.datasource.path == datasource.node.path

        child = composed_root.placeholders[0]
        assert (child.id, child.key) == (child_placeholder.id, child_key)
        assert [placement.id for placement in child.placements] == [child_placement.id]
        grandchild = child.placements[0].placeholders[0]
        assert (grandchild.id, grandchild.key) == (grandchild_placeholder.id, grandchild_key)
        assert grandchild.placements == []

        assert root.placements[1].datasource is None
        assert root.placements[1].placeholders == []

