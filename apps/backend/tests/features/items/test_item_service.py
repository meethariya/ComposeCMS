from collections.abc import Awaitable, Callable
from typing import cast
from uuid import UUID, uuid4

import pytest
from strawberry import UNSET
from strawberry.scalars import JSON

from app.core.exceptions import NotFoundError, ValidationError
from app.core.field_types.base import NodeType
from app.features.items.graphql import (
    ItemFieldInput,
    ItemInput,
    ItemType,
    UpdateItemFieldInput,
    UpdateItemInput,
)
from app.features.layout.graphql import CreateLayoutInput
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType, UpdateNodeInput
from app.features.templates.graphql import TemplateFieldType, TemplateType, UpdateTemplateInput
from app.graphql.schema import schema
from app.graphql.services import ServiceFactory

ItemFactory = Callable[[UUID, UUID], Awaitable[ItemType]]
TemplateFactory = Callable[[UUID], Awaitable[TemplateType]]
TemplateFieldFactory = Callable[..., Awaitable[TemplateFieldType]]


async def create_group(
    services: ServiceFactory, template: TemplateType, name: str = "content"
) -> NodeTypeType:
    return await services.nodes.create(
        CreateNodeInput(
            name=name, parent_id=template.node.id, node_type=NodeType.TEMPLATE_FIELD_GROUP
        )
    )


class TestCreateItem:
    async def test_creates_item_node_and_persists_template_reference(
        self,
        services: ServiceFactory,
        item_workspace: NodeTypeType,
        create_item_template: TemplateFactory,
        create_item: ItemFactory,
    ) -> None:
        template = await create_item_template(item_workspace.id)
        item = await create_item(item_workspace.id, template.id)
        persisted = await services.items.get_by_id(item.id)

        assert persisted is not None
        assert persisted.id == item.id
        assert persisted.template_id == template.id
        assert persisted.node is not None
        assert persisted.node.node_type == NodeType.ITEM
        assert persisted.node.parent_id == item_workspace.id
        assert await services.items.get_by_node_id(persisted.node.id) is not None

    async def test_accepts_template_node_id_and_stores_template_id(
        self,
        item_workspace: NodeTypeType,
        create_item_template: TemplateFactory,
        create_item: ItemFactory,
    ) -> None:
        template = await create_item_template(item_workspace.id)
        item = await create_item(item_workspace.id, template.node.id)

        assert item.template_id == template.id

    async def test_rejects_unknown_template(
        self, services: ServiceFactory, item_workspace: NodeTypeType
    ) -> None:
        with pytest.raises(NotFoundError):
            await services.items.create(
                ItemInput(
                    node=CreateNodeInput(name="orphan", parent_id=item_workspace.id),
                    template_id=uuid4(),
                )
            )


class TestGetItem:
    def test_page_field_is_exposed_on_authoring_schema(self) -> None:
        assert "page: PageJSON" in schema.as_str()

    async def test_gets_item_by_id_node_id_and_path(
        self,
        services: ServiceFactory,
        item_workspace: NodeTypeType,
        create_item_template: TemplateFactory,
        create_item: ItemFactory,
    ) -> None:
        template = await create_item_template(item_workspace.id)
        item = await create_item(item_workspace.id, template.id)
        assert item.node is not None

        item_by_id = await services.items.get_by_id(item.id)
        assert item_by_id is not None
        assert item_by_id.id == item.id
        assert await services.items.get_page(item.id) is None

        item_by_node = await services.items.get_by_node_id(item.node.id)
        assert item_by_node is not None
        assert item_by_node.id == item.id

        item_by_path = await services.items.get_by_path(item.node.path)
        assert item_by_path is not None
        assert item_by_path.id == item.id
        assert await services.items.get_by_id(uuid4()) is None

    async def test_missing_node_raises_not_found_and_non_item_paths_return_none(
        self,
        services: ServiceFactory,
        item_workspace: NodeTypeType,
    ) -> None:
        with pytest.raises(NotFoundError):
            await services.items.get_by_node_id(uuid4())
        assert await services.items.get_by_path(f"/missing-{uuid4().hex}") is None
        assert await services.items.get_by_path(item_workspace.path) is None


class TestUpdateItem:
    async def test_updates_node_fields_and_preserves_unsupplied_fields(
        self,
        services: ServiceFactory,
        item_workspace: NodeTypeType,
        create_item_template: TemplateFactory,
        create_item: ItemFactory,
        create_template_field: TemplateFieldFactory,
        string_field_type,
    ) -> None:
        template = await create_item_template(item_workspace.id)
        group = await create_group(services, template)
        title = await create_template_field(group.id, string_field_type.id, "title")
        subtitle = await create_template_field(group.id, string_field_type.id, "subtitle")
        item = await create_item(item_workspace.id, template.id)
        renamed = f"renamed-{uuid4().hex}"

        updated = await services.items.update(
            item.node.id,
            UpdateItemInput(
                node=UpdateNodeInput(name=renamed, display_name="Article"),
                fields=[
                    UpdateItemFieldInput(template_field_id=title.id, value=cast(JSON, "First")),
                    UpdateItemFieldInput(template_field_id=subtitle.id, value=cast(JSON, "Second")),
                ],
            ),
        )
        fields = await services.item_fields.get_by_item_id(item.id)

        assert updated is not None
        assert updated.node is not None
        assert updated.node.name == renamed
        assert updated.node.display_name == "Article"
        assert {field.template_field_id: field.value for field in fields} == {
            title.id: "First",
            subtitle.id: "Second",
        }

        await services.items.update(
            item.node.id,
            UpdateItemInput(fields=[UpdateItemFieldInput(template_field_id=title.id, value=UNSET)]),
        )
        fields_by_template_field_id = {
            field.template_field_id: field
            for field in await services.item_fields.get_by_item_id(item.id)
        }
        assert fields_by_template_field_id[title.id].value == "First"

    async def test_updates_existing_item_field_and_ignores_unchanged_value(
        self,
        services: ServiceFactory,
        item_workspace: NodeTypeType,
        create_item_template: TemplateFactory,
        create_item: ItemFactory,
        create_template_field: TemplateFieldFactory,
        string_field_type,
    ) -> None:
        template = await create_item_template(item_workspace.id)
        group = await create_group(services, template)
        field = await create_template_field(group.id, string_field_type.id)
        item = await create_item(item_workspace.id, template.id)
        await services.items.update(
            item.node.id,
            UpdateItemInput(
                fields=[
                    UpdateItemFieldInput(template_field_id=field.id, value=cast(JSON, "Before"))
                ]
            ),
        )
        stored = (await services.item_fields.get_by_item_id(item.id))[0]
        timestamp = stored.updated_at

        same = await services.items.update(
            item.node.id,
            UpdateItemInput(
                fields=[
                    UpdateItemFieldInput(template_field_id=field.id, value=cast(JSON, "Before"))
                ]
            ),
        )
        assert same is not None
        assert same.id == item.id
        assert (await services.item_fields.get_by_item_id(item.id))[0].updated_at == timestamp

        await services.items.update(
            item.node.id,
            UpdateItemInput(
                fields=[UpdateItemFieldInput(template_field_id=field.id, value=cast(JSON, "After"))]
            ),
        )
        assert (await services.item_fields.get_by_item_id(item.id))[0].value == "After"

    async def test_missing_item_field_and_invalid_value_raise(
        self,
        services: ServiceFactory,
        item_workspace: NodeTypeType,
        create_item_template: TemplateFactory,
        create_item: ItemFactory,
        create_template_field: TemplateFieldFactory,
        string_field_type,
    ) -> None:
        template = await create_item_template(item_workspace.id)
        group = await create_group(services, template)
        field = await create_template_field(
            group.id, string_field_type.id, is_required=False, min_length=3
        )
        item = await create_item(item_workspace.id, template.id)

        with pytest.raises(NotFoundError):
            await services.items.update(uuid4(), UpdateItemInput())
        with pytest.raises(NotFoundError):
            await services.items.update(
                item.node.id,
                UpdateItemInput(
                    fields=[UpdateItemFieldInput(template_field_id=uuid4(), value=cast(JSON, "x"))]
                ),
            )
        with pytest.raises(ValidationError):
            await services.items.update(
                item.node.id,
                UpdateItemInput(
                    fields=[UpdateItemFieldInput(template_field_id=field.id, value=cast(JSON, "x"))]
                ),
            )


class TestEffectiveItemFields:
    async def test_returns_inherited_fields_with_defaults_and_authored_values(
        self,
        services: ServiceFactory,
        item_workspace: NodeTypeType,
        create_item_template: TemplateFactory,
        create_item: ItemFactory,
        create_template_field: TemplateFieldFactory,
        string_field_type,
    ) -> None:
        base = await create_item_template(item_workspace.id)
        derived = await create_item_template(item_workspace.id)
        group = await create_group(services, base)
        inherited = await create_template_field(
            group.id, string_field_type.id, default_value=cast(JSON, "default")
        )
        await services.templates.update(derived.id, UpdateTemplateInput(base_templates=[base.id]))
        item = await create_item(item_workspace.id, derived.id)

        effective = await services.items.get_effective_field_groups(item.id)
        assert len(effective) == 1
        assert effective[0].node is not None
        assert effective[0].node.id == group.id
        assert effective[0].fields[0].template_field_id == inherited.id
        assert effective[0].fields[0].id is None
        assert effective[0].fields[0].value == "default"

        await services.items.update(
            item.node.id,
            UpdateItemInput(
                fields=[
                    UpdateItemFieldInput(
                        template_field_id=inherited.id, value=cast(JSON, "authored")
                    )
                ]
            ),
        )
        effective = await services.items.get_effective_field_groups(item.id)
        assert effective[0].fields[0].value == "authored"
        assert effective[0].fields[0].id is not None

    async def test_missing_item_raises_not_found(self, services: ServiceFactory) -> None:
        with pytest.raises(NotFoundError):
            await services.items.get_effective_field_groups(uuid4())

    async def test_effective_layout_is_none_or_inherited_from_base_template(
        self,
        services: ServiceFactory,
        item_workspace: NodeTypeType,
        create_item_template: TemplateFactory,
    ) -> None:
        base = await create_item_template(item_workspace.id)
        derived = await create_item_template(item_workspace.id)
        assert await services.items.get_effective_layout(derived.id) is None

        layout = await services.layout.create(
            CreateLayoutInput(
                node=CreateNodeInput(name=f"layout-{uuid4().hex}", parent_id=item_workspace.id)
            )
        )
        await services.templates.update(base.id, UpdateTemplateInput(layout_id=layout.id))
        await services.templates.update(derived.id, UpdateTemplateInput(base_templates=[base.id]))

        effective_layout = await services.items.get_effective_layout(derived.id)
        assert effective_layout is not None
        assert effective_layout.id == layout.id


class TestItemFields:
    async def test_create_get_list_and_update_field(
        self,
        services: ServiceFactory,
        item_workspace: NodeTypeType,
        create_item_template: TemplateFactory,
        create_item: ItemFactory,
        create_template_field: TemplateFieldFactory,
        string_field_type,
    ) -> None:
        template = await create_item_template(item_workspace.id)
        group = await create_group(services, template)
        template_field = await create_template_field(group.id, string_field_type.id)
        item = await create_item(item_workspace.id, template.id)

        created = await services.item_fields.create(
            ItemFieldInput(
                item_id=item.id,
                template_field_id=template_field.id,
                value=cast(JSON, "Initial"),
            )
        )
        assert created.id is not None
        assert created.value == "Initial"
        created_stored = await services.item_fields.get(created.id)
        assert created_stored is not None
        assert created_stored.id == created.id
        assert [field.id for field in await services.item_fields.get_by_item_id(item.id)] == [
            created.id
        ]

        updated = await services.item_fields.update(
            created.id,
            ItemFieldInput(
                item_id=item.id,
                template_field_id=template_field.id,
                value=cast(JSON, "Updated"),
            ),
        )
        assert updated is not None
        assert updated.value == "Updated"
        assert await services.item_fields.get(uuid4()) is None
        assert (
            await services.item_fields.update(
                uuid4(),
                ItemFieldInput(
                    item_id=item.id,
                    template_field_id=template_field.id,
                    value=cast(JSON, "ignored"),
                ),
            )
            is None
        )

    async def test_accepts_template_field_node_id_and_rejects_missing_or_invalid_field(
        self,
        services: ServiceFactory,
        item_workspace: NodeTypeType,
        create_item_template: TemplateFactory,
        create_item: ItemFactory,
        create_template_field: TemplateFieldFactory,
        string_field_type,
    ) -> None:
        template = await create_item_template(item_workspace.id)
        group = await create_group(services, template)
        template_field = await create_template_field(
            group.id,
            string_field_type.id,
            is_required=True,
            min_length=2,
            default_value=cast(JSON, "ff"),
        )
        item = await create_item(item_workspace.id, template.id)

        result = await services.item_fields.create(
            ItemFieldInput(
                item_id=item.id,
                template_field_id=template_field.node.id,
                value=cast(JSON, "ok"),
            )
        )
        assert result.id is not None
        assert result.template_field_id == template_field.id

        with pytest.raises(NotFoundError):
            await services.item_fields.create(
                ItemFieldInput(
                    item_id=item.id,
                    template_field_id=uuid4(),
                    value=cast(JSON, "ok"),
                )
            )
        with pytest.raises(ValidationError):
            await services.item_fields.update(
                result.id,
                ItemFieldInput(
                    item_id=item.id,
                    template_field_id=template_field.id,
                    value=cast(JSON, "x"),
                ),
            )
        with pytest.raises(ValidationError):
            await services.item_fields.create(
                ItemFieldInput(item_id=item.id, template_field_id=template_field.id, value=None)
            )


class TestDeleteAndCopyItem:
    async def test_deletes_item_tree_fields_and_returns_false_when_missing(
        self,
        services: ServiceFactory,
        item_workspace: NodeTypeType,
        create_item_template: TemplateFactory,
        create_item: ItemFactory,
        create_template_field: TemplateFieldFactory,
        string_field_type,
    ) -> None:
        template = await create_item_template(item_workspace.id)
        group = await create_group(services, template)
        field = await create_template_field(group.id, string_field_type.id)
        item = await create_item(item_workspace.id, template.id)
        item_field = await services.item_fields.create(
            ItemFieldInput(
                item_id=item.id,
                template_field_id=field.id,
                value=cast(JSON, "value"),
            )
        )
        assert item.node is not None
        assert item_field.id is not None

        assert await services.items.delete(item.id) is True
        assert await services.items.get_by_id(item.id) is None
        assert await services.nodes.get_by_id(item.node.id) is None
        assert await services.item_fields.get(item_field.id) is None
        assert await services.items.delete(item.id) is False

    async def test_copies_item_and_authored_fields_without_changing_source(
        self,
        services: ServiceFactory,
        item_workspace: NodeTypeType,
        create_item_template: TemplateFactory,
        create_item: ItemFactory,
        create_template_field: TemplateFieldFactory,
        string_field_type,
    ) -> None:
        template = await create_item_template(item_workspace.id)
        group = await create_group(services, template)
        field = await create_template_field(group.id, string_field_type.id)
        source = await create_item(item_workspace.id, template.id)
        assert source.node is not None
        await services.item_fields.create(
            ItemFieldInput(
                item_id=source.id,
                template_field_id=field.id,
                value=cast(JSON, "copied value"),
            )
        )

        copied_node = await services.copy.copy(source.node.id, item_workspace.id)
        copied = await services.items.get_by_node_id(copied_node.id)
        assert copied is not None
        copied_fields = await services.item_fields.get_by_item_id(copied.id)

        assert copied.id != source.id
        assert copied.node is not None
        assert copied.node.id != source.node.id
        assert copied.template_id == source.template_id
        assert copied_fields[0].id != (await services.item_fields.get_by_item_id(source.id))[0].id
        assert copied_fields[0].value == "copied value"
        assert (await services.item_fields.get_by_item_id(source.id))[0].value == "copied value"
