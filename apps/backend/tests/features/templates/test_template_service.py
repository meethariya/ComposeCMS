from collections.abc import Awaitable, Callable
from typing import cast
from uuid import UUID, uuid4

import pytest
from strawberry.scalars import JSON

from app.core.exceptions import ConflictError, NotFoundError, ValidationError
from app.core.field_types.base import NodeType, StorageType
from app.features.field_types.graphql import CreateFieldTypeInput, FieldTypeType
from app.features.layout.graphql import CreateLayoutInput
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType, UpdateNodeInput
from app.features.templates.graphql import (
    CreateTemplateFieldInput,
    TemplateDesignerFieldInput,
    TemplateDesignerGroupInput,
    TemplateDesignerInput,
    TemplateType,
    UpdateTemplateFieldInput,
    UpdateTemplateInput,
)
from app.graphql.services import ServiceFactory

TemplateFactory = Callable[[UUID], Awaitable[TemplateType]]


@pytest.fixture
async def string_field_type(services: ServiceFactory) -> FieldTypeType:
    return await services.field_types.create(
        CreateFieldTypeInput(name=f"test_string_{uuid4().hex}", storage_type=StorageType.STRING)
    )


@pytest.fixture
async def integer_field_type(services: ServiceFactory) -> FieldTypeType:
    return await services.field_types.create(
        CreateFieldTypeInput(name=f"test_integer_{uuid4().hex}", storage_type=StorageType.INTEGER)
    )


class TestCreateTemplate:
    async def test_creates_template_node_and_persists_template(
        self,
        services: ServiceFactory,
        template_workspace: NodeTypeType,
    ) -> None:
        name = f"article-{uuid4().hex}"

        created = await services.templates.create(
            CreateNodeInput(name=name, parent_id=template_workspace.id)
        )
        persisted = await services.templates.get_by_id(created.id)

        assert persisted is not None
        assert persisted.id == created.id
        assert persisted.layout_id is None
        assert persisted.node.name == name
        assert persisted.node.parent_id == template_workspace.id
        assert persisted.node.node_type == NodeType.TEMPLATE


class TestGetTemplate:
    async def test_get_by_node_id_and_path_return_template(
        self,
        services: ServiceFactory,
        create_template: TemplateFactory,
        template_workspace: NodeTypeType,
    ) -> None:
        template = await create_template(template_workspace.id)

        by_node = await services.templates.get_by_node_id(template.node.id)
        by_path = await services.templates.get_by_path(template.node.path)

        assert by_node is not None and by_node.id == template.id
        assert by_path is not None and by_path.id == template.id

    async def test_get_by_id_returns_none_for_missing_template(
        self, services: ServiceFactory
    ) -> None:
        assert await services.templates.get_by_id(uuid4()) is None

    async def test_get_by_path_raises_for_missing_node(self, services: ServiceFactory) -> None:
        with pytest.raises(NotFoundError):
            await services.templates.get_by_path(f"/absent-{uuid4().hex}")

    async def test_get_base_templates_returns_assigned_templates(
        self,
        services: ServiceFactory,
        create_template: TemplateFactory,
        template_workspace: NodeTypeType,
    ) -> None:
        first = await create_template(template_workspace.id)
        second = await create_template(template_workspace.id)
        derived = await create_template(template_workspace.id)
        await services.templates.update(
            derived.id, UpdateTemplateInput(base_templates=[second.id, first.id])
        )

        result = await services.templates.get_base_templates(derived.id)

        assert {template.id for template in result} == {first.id, second.id}
        assert await services.templates.get_base_templates(uuid4()) == []


class TestUpdateTemplate:
    async def test_updates_node_and_keeps_descendant_path_current(
        self,
        services: ServiceFactory,
        create_template: TemplateFactory,
        template_workspace: NodeTypeType,
    ) -> None:
        template = await create_template(template_workspace.id)
        group = await services.nodes.create(
            CreateNodeInput(
                name="content",
                parent_id=template.node.id,
                node_type=NodeType.TEMPLATE_FIELD_GROUP,
            )
        )
        renamed = f"renamed-{uuid4().hex}"

        result = await services.templates.update(
            template.id,
            UpdateTemplateInput(
                node=UpdateNodeInput(name=renamed, display_name="Article template")
            ),
        )

        assert result is not None
        assert result.node.name == renamed
        assert result.node.display_name == "Article template"
        assert await services.nodes.get_by_path(f"{result.node.path}/{group.name}") is not None

    async def test_returns_none_for_missing_template(self, services: ServiceFactory) -> None:
        assert await services.templates.update(uuid4(), UpdateTemplateInput()) is None

    async def test_rejects_missing_base_template_and_inheritance_cycle(
        self,
        services: ServiceFactory,
        create_template: TemplateFactory,
        template_workspace: NodeTypeType,
    ) -> None:
        base = await create_template(template_workspace.id)
        derived = await create_template(template_workspace.id)

        with pytest.raises(NotFoundError):
            await services.templates.update(
                derived.id, UpdateTemplateInput(base_templates=[uuid4()])
            )

        await services.templates.update(derived.id, UpdateTemplateInput(base_templates=[base.id]))
        with pytest.raises(ConflictError):
            await services.templates.update(
                base.id, UpdateTemplateInput(base_templates=[derived.id])
            )

    async def test_removes_self_and_duplicate_base_template_ids(
        self,
        services: ServiceFactory,
        create_template: TemplateFactory,
        template_workspace: NodeTypeType,
    ) -> None:
        base = await create_template(template_workspace.id)
        derived = await create_template(template_workspace.id)

        await services.templates.update(
            derived.id,
            UpdateTemplateInput(base_templates=[derived.id, base.id, base.id]),
        )

        assert [item.id for item in await services.templates.get_base_templates(derived.id)] == [
            base.id
        ]
        await services.templates.update(derived.id, UpdateTemplateInput(base_templates=[]))
        assert await services.templates.get_base_templates(derived.id) == []


class TestTemplateDesigner:
    async def test_creates_updates_and_removes_groups_and_fields(
        self,
        services: ServiceFactory,
        create_template: TemplateFactory,
        template_workspace: NodeTypeType,
        string_field_type: FieldTypeType,
    ) -> None:
        template = await create_template(template_workspace.id)
        created = await services.templates.template_designer(
            TemplateDesignerInput(
                template_id=template.id,
                groups=[
                    TemplateDesignerGroupInput(
                        name="content",
                        fields=[
                            TemplateDesignerFieldInput(
                                name="title",
                                field_type_id=string_field_type.id,
                                is_shared=False,
                                is_unversioned=False,
                            )
                        ],
                    )
                ],
            )
        )
        group = (await services.templates.get_groups(created.node.id))[0]
        field = (await services.templates.get_fields(group.node.id))[0]

        updated = await services.templates.template_designer(
            TemplateDesignerInput(
                template_id=template.id,
                groups=[
                    TemplateDesignerGroupInput(
                        id=group.node.id,
                        name="main-content",
                        fields=[
                            TemplateDesignerFieldInput(
                                id=field.id,
                                name="heading",
                                field_type_id=string_field_type.id,
                                source="content",
                                is_shared=True,
                                is_unversioned=False,
                            ),
                            TemplateDesignerFieldInput(
                                name="summary",
                                field_type_id=string_field_type.id,
                                is_shared=False,
                                is_unversioned=True,
                            ),
                        ],
                    )
                ],
            )
        )
        fields = await services.templates.get_fields(group.node.id)
        assert updated.node.has_children is True
        assert [item.node.name for item in fields] == ["heading", "summary"]
        assert fields[0].source == "content"
        assert fields[0].is_shared is True
        assert await services.nodes.get_by_path(f"{template.node.path}/main-content/heading")
        field_ids = [item.node.id for item in fields]

        await services.templates.template_designer(
            TemplateDesignerInput(template_id=template.id, groups=[])
        )
        assert await services.templates.get_groups(template.node.id) == []
        assert await services.nodes.get_by_id(group.node.id) is None
        for field_id in field_ids:
            assert await services.nodes.get_by_id(field_id) is None

    async def test_rejects_missing_template(self, services: ServiceFactory) -> None:
        with pytest.raises(NotFoundError):
            await services.templates.template_designer(
                TemplateDesignerInput(template_id=uuid4(), groups=[])
            )


class TestEffectiveTemplateInheritance:
    async def test_returns_effective_groups_fields_and_layout_from_base(
        self,
        services: ServiceFactory,
        create_template: TemplateFactory,
        template_workspace: NodeTypeType,
        string_field_type: FieldTypeType,
    ) -> None:
        base = await create_template(template_workspace.id)
        derived = await create_template(template_workspace.id)
        await services.templates.template_designer(
            TemplateDesignerInput(
                template_id=base.id,
                groups=[
                    TemplateDesignerGroupInput(
                        name="content",
                        fields=[
                            TemplateDesignerFieldInput(
                                name="title",
                                field_type_id=string_field_type.id,
                                is_shared=False,
                                is_unversioned=False,
                            )
                        ],
                    )
                ],
            )
        )
        layout = await services.layout.create(
            CreateLayoutInput(
                node=CreateNodeInput(name=f"layout-{uuid4().hex}", parent_id=template_workspace.id)
            )
        )
        await services.templates.update(base.id, UpdateTemplateInput(layout_id=layout.id))
        await services.templates.update(derived.id, UpdateTemplateInput(base_templates=[base.id]))

        groups = await services.templates.get_effective_groups(derived.id)
        fields = await services.template_util.get_effective_fields(derived.id)
        effective_layout = await services.template_util.get_effective_layout(derived.id)

        assert [group.node.name for group in groups] == ["content"]
        assert [field.node.name for field in fields] == ["title"]
        assert effective_layout is not None and effective_layout.id == layout.id

    async def test_orders_effective_groups_by_base_template_sort_order(
        self,
        services: ServiceFactory,
        create_template: TemplateFactory,
        template_workspace: NodeTypeType,
    ) -> None:
        first_base = await create_template(template_workspace.id)
        second_base = await create_template(template_workspace.id)
        derived = await create_template(template_workspace.id)
        for template, group_name in ((first_base, "first-group"), (second_base, "second-group")):
            await services.nodes.create(
                CreateNodeInput(
                    name=group_name,
                    parent_id=template.node.id,
                    node_type=NodeType.TEMPLATE_FIELD_GROUP,
                )
            )

        await services.templates.update(
            derived.id,
            UpdateTemplateInput(base_templates=[second_base.id, first_base.id]),
        )

        groups = await services.templates.get_effective_groups(derived.id)

        assert [group.node.name for group in groups] == ["second-group", "first-group"]

    async def test_preserves_effective_group_order_when_base_templates_are_node_ids(
        self,
        services: ServiceFactory,
        create_template: TemplateFactory,
        template_workspace: NodeTypeType,
    ) -> None:
        first_base = await create_template(template_workspace.id)
        second_base = await create_template(template_workspace.id)
        derived = await create_template(template_workspace.id)
        for template, group_name in ((first_base, "first-group"), (second_base, "second-group")):
            await services.nodes.create(
                CreateNodeInput(
                    name=group_name,
                    parent_id=template.node.id,
                    node_type=NodeType.TEMPLATE_FIELD_GROUP,
                )
            )

        await services.templates.update(
            derived.id,
            UpdateTemplateInput(base_templates=[second_base.node.id, first_base.node.id]),
        )

        groups = await services.templates.get_effective_groups(derived.id)

        assert [group.node.name for group in groups] == ["second-group", "first-group"]


class TestTemplateField:
    async def test_create_read_update_and_delete_field(
        self,
        services: ServiceFactory,
        template_workspace: NodeTypeType,
        create_template: TemplateFactory,
        string_field_type: FieldTypeType,
    ):
        template = await create_template(template_workspace.id)
        group = await services.nodes.create(
            CreateNodeInput(
                name="content",
                parent_id=template.node.id,
                node_type=NodeType.TEMPLATE_FIELD_GROUP,
            )
        )
        field = await services.template_fields.create(
            CreateTemplateFieldInput(
                field_type_id=string_field_type.id,
                node=CreateNodeInput(
                    name="title", parent_id=group.id, node_type=NodeType.TEMPLATE_FIELD
                ),
                default_value=cast(JSON, "Welcome"),
            )
        )

        loaded = await services.template_fields.get_by_id(field.id)
        assert loaded is not None and loaded.default_value == "Welcome"
        by_node = await services.template_fields.get_by_node_id(field.node.id)
        by_path = await services.template_fields.get_by_path(field.node.path)
        assert by_node is not None and by_node.id == field.id
        assert by_path is not None and by_path.id == field.id

        updated = await services.template_fields.update(
            UpdateTemplateFieldInput(id=field.id, source="content:title", is_shared=True)
        )
        assert updated is not None and updated.source == "content:title"
        assert updated.is_shared is True
        assert await services.template_fields.delete(field.id) is True
        assert await services.template_fields.get_by_id(field.id) is None
        assert await services.template_fields.delete(field.id) is False

    async def test_validates_required_default_and_regex(
        self,
        services: ServiceFactory,
        template_workspace: NodeTypeType,
        create_template: TemplateFactory,
        string_field_type: FieldTypeType,
    ) -> None:
        template = await create_template(template_workspace.id)
        group = await services.nodes.create(
            CreateNodeInput(
                name="content",
                parent_id=template.node.id,
                node_type=NodeType.TEMPLATE_FIELD_GROUP,
            )
        )
        with pytest.raises(ValidationError):
            await services.template_fields.create(
                CreateTemplateFieldInput(
                    field_type_id=string_field_type.id,
                    node=CreateNodeInput(
                        name="title", parent_id=group.id, node_type=NodeType.TEMPLATE_FIELD
                    ),
                    is_required=True,
                )
            )

        with pytest.raises(ValidationError):
            await services.template_fields.create(
                CreateTemplateFieldInput(
                    field_type_id=string_field_type.id,
                    node=CreateNodeInput(
                        name="subtitle", parent_id=group.id, node_type=NodeType.TEMPLATE_FIELD
                    ),
                    regex="[",
                )
            )

    async def test_invalid_group_and_missing_field_errors(
        self,
        services: ServiceFactory,
        template_workspace: NodeTypeType,
        create_template: TemplateFactory,
        string_field_type: FieldTypeType,
    ) -> None:
        template = await create_template(template_workspace.id)
        with pytest.raises(ConflictError):
            await services.template_fields.create(
                CreateTemplateFieldInput(
                    field_type_id=string_field_type.id,
                    node=CreateNodeInput(
                        name="orphan", parent_id=template.node.id, node_type=NodeType.TEMPLATE_FIELD
                    ),
                )
            )
        with pytest.raises(NotFoundError):
            await services.template_fields.update(UpdateTemplateFieldInput(id=uuid4()))
        assert await services.template_fields.get_by_id(uuid4()) is None


class TestDeleteTemplate:
    async def test_deletes_template_tree_and_returns_false_when_missing(
        self,
        services: ServiceFactory,
        create_template: TemplateFactory,
        template_workspace: NodeTypeType,
    ) -> None:
        template = await create_template(template_workspace.id)
        group = await services.nodes.create(
            CreateNodeInput(
                name="content",
                parent_id=template.node.id,
                node_type=NodeType.TEMPLATE_FIELD_GROUP,
            )
        )

        assert await services.templates.delete(template.id) is True
        assert await services.templates.get_by_id(template.id) is None
        assert await services.nodes.get_by_id(group.id) is None
        assert await services.templates.delete(template.id) is False


class TestCopyTemplate:
    async def test_copies_template_inheritance_and_descendant_tree(
        self,
        services: ServiceFactory,
        create_template: TemplateFactory,
        template_workspace: NodeTypeType,
        string_field_type: FieldTypeType,
    ) -> None:
        base = await create_template(template_workspace.id)
        source = await create_template(template_workspace.id)
        await services.templates.update(source.id, UpdateTemplateInput(base_templates=[base.id]))
        group = await services.nodes.create(
            CreateNodeInput(
                name="content",
                parent_id=source.node.id,
                node_type=NodeType.TEMPLATE_FIELD_GROUP,
            )
        )
        field = await services.template_fields.create(
            CreateTemplateFieldInput(
                field_type_id=string_field_type.id,
                node=CreateNodeInput(
                    name="title", parent_id=group.id, node_type=NodeType.TEMPLATE_FIELD
                ),
                default_value=cast(JSON, "Welcome"),
                is_shared=True,
            )
        )

        copied_node = await services.copy.copy(source.node.id, template_workspace.id)
        copied = await services.templates.get_by_node_id(copied_node.id)

        assert copied is not None
        assert copied.id != source.id
        assert copied.node.id != source.node.id
        assert copied.node.name == f"copy-of-{source.node.name}"
        assert [item.id for item in await services.templates.get_base_templates(copied.id)] == [
            base.id
        ]
        copied_groups = await services.templates.get_groups(copied.node.id)
        assert len(copied_groups) == 1
        copied_group = copied_groups[0].node
        assert copied_group.id != group.id
        assert copied_group.path == f"{copied.node.path}/{group.name}"

        copied_fields = await services.templates.get_fields(copied_group.id)
        assert len(copied_fields) == 1
        copied_field = copied_fields[0]
        assert copied_field.id != field.id
        assert copied_field.node.id != field.node.id
        assert copied_field.node.path == f"{copied_group.path}/{field.node.name}"
        assert copied_field.field_type.id == string_field_type.id
        assert copied_field.default_value == "Welcome"
        assert copied_field.is_shared is True

    async def test_rejects_copy_into_descendant(
        self,
        services: ServiceFactory,
        create_template: TemplateFactory,
        template_workspace: NodeTypeType,
    ) -> None:
        source = await create_template(template_workspace.id)
        group = await services.nodes.create(
            CreateNodeInput(
                name="content",
                parent_id=source.node.id,
                node_type=NodeType.TEMPLATE_FIELD_GROUP,
            )
        )

        with pytest.raises(ConflictError):
            await services.copy.copy(source.node.id, group.id)


class TestCopyTemplateFieldGroup:
    async def test_copies_group_and_its_field_to_another_template(
        self,
        services: ServiceFactory,
        create_template: TemplateFactory,
        template_workspace: NodeTypeType,
        string_field_type: FieldTypeType,
    ) -> None:
        source_template = await create_template(template_workspace.id)
        target_template = await create_template(template_workspace.id)
        source_group = await services.nodes.create(
            CreateNodeInput(
                name="content",
                parent_id=source_template.node.id,
                node_type=NodeType.TEMPLATE_FIELD_GROUP,
            )
        )
        source_field = await services.template_fields.create(
            CreateTemplateFieldInput(
                field_type_id=string_field_type.id,
                node=CreateNodeInput(
                    name="title", parent_id=source_group.id, node_type=NodeType.TEMPLATE_FIELD
                ),
                default_value=cast(JSON, "Group copy"),
            )
        )

        copied_group = await services.copy.copy(source_group.id, target_template.node.id)

        assert copied_group.id != source_group.id
        assert copied_group.parent_id == target_template.node.id
        assert copied_group.path == f"{target_template.node.path}/{source_group.name}"
        copied_fields = await services.templates.get_fields(copied_group.id)
        assert len(copied_fields) == 1
        assert copied_fields[0].id != source_field.id
        assert copied_fields[0].default_value == "Group copy"
        assert copied_fields[0].field_type.id == string_field_type.id


class TestCopyTemplateField:
    async def test_copies_field_values_to_another_group(
        self,
        services: ServiceFactory,
        create_template: TemplateFactory,
        template_workspace: NodeTypeType,
        string_field_type: FieldTypeType,
    ) -> None:
        source_template = await create_template(template_workspace.id)
        target_template = await create_template(template_workspace.id)
        source_group = await services.nodes.create(
            CreateNodeInput(
                name="source",
                parent_id=source_template.node.id,
                node_type=NodeType.TEMPLATE_FIELD_GROUP,
            )
        )
        target_group = await services.nodes.create(
            CreateNodeInput(
                name="target",
                parent_id=target_template.node.id,
                node_type=NodeType.TEMPLATE_FIELD_GROUP,
            )
        )
        source_field = await services.template_fields.create(
            CreateTemplateFieldInput(
                field_type_id=string_field_type.id,
                node=CreateNodeInput(
                    name="title", parent_id=source_group.id, node_type=NodeType.TEMPLATE_FIELD
                ),
                source="content:title",
                default_value=cast(JSON, "Copied value"),
                is_shared=True,
                is_unversioned=True,
                is_required=True,
                regex="^[A-Z]",
                min_length=2,
                max_length=30,
            )
        )

        copied_node = await services.copy.copy(source_field.node.id, target_group.id)
        copied_field = await services.template_fields.get_by_node_id(copied_node.id)

        assert copied_field is not None
        assert copied_field.id != source_field.id
        assert copied_field.node.id != source_field.node.id
        assert copied_field.node.parent_id == target_group.id
        assert copied_field.node.path == f"{target_group.path}/{source_field.node.name}"
        assert copied_field.field_type.id == string_field_type.id
        assert copied_field.source == "content:title"
        assert copied_field.default_value == "Copied value"
        assert copied_field.is_shared is True
        assert copied_field.is_unversioned is True
        assert copied_field.is_required is True
        assert copied_field.regex == "^[A-Z]"
        assert copied_field.min_length == 2
        assert copied_field.max_length == 30


class TestTemplateHierarchyRestrictions:
    async def test_rejects_creating_groups_and_fields_under_invalid_parents(
        self,
        services: ServiceFactory,
        create_template: TemplateFactory,
        template_workspace: NodeTypeType,
    ) -> None:
        template = await create_template(template_workspace.id)

        with pytest.raises(ConflictError):
            await services.nodes.create(
                CreateNodeInput(
                    name="invalid-group",
                    parent_id=template_workspace.id,
                    node_type=NodeType.TEMPLATE_FIELD_GROUP,
                )
            )

        with pytest.raises(ConflictError):
            await services.nodes.create(
                CreateNodeInput(
                    name="invalid-field",
                    parent_id=template.node.id,
                    node_type=NodeType.TEMPLATE_FIELD,
                )
            )

    async def test_rejects_copying_groups_and_fields_to_invalid_parents(
        self,
        services: ServiceFactory,
        create_template: TemplateFactory,
        template_workspace: NodeTypeType,
        string_field_type: FieldTypeType,
    ) -> None:
        template = await create_template(template_workspace.id)
        group = await services.nodes.create(
            CreateNodeInput(
                name="content",
                parent_id=template.node.id,
                node_type=NodeType.TEMPLATE_FIELD_GROUP,
            )
        )
        field = await services.template_fields.create(
            CreateTemplateFieldInput(
                field_type_id=string_field_type.id,
                node=CreateNodeInput(
                    name="title", parent_id=group.id, node_type=NodeType.TEMPLATE_FIELD
                ),
            )
        )

        with pytest.raises(ConflictError):
            await services.copy.copy(group.id, template_workspace.id)
        with pytest.raises(ConflictError):
            await services.copy.copy(field.node.id, template.node.id)

        assert await services.nodes.get_by_id(group.id) is not None
        assert await services.template_fields.get_by_id(field.id) is not None

    async def test_rejects_moving_groups_and_fields_to_invalid_parents(
        self,
        services: ServiceFactory,
        create_template: TemplateFactory,
        template_workspace: NodeTypeType,
        string_field_type: FieldTypeType,
    ) -> None:
        template = await create_template(template_workspace.id)
        group = await services.nodes.create(
            CreateNodeInput(
                name="content",
                parent_id=template.node.id,
                node_type=NodeType.TEMPLATE_FIELD_GROUP,
            )
        )
        field = await services.template_fields.create(
            CreateTemplateFieldInput(
                field_type_id=string_field_type.id,
                node=CreateNodeInput(
                    name="title", parent_id=group.id, node_type=NodeType.TEMPLATE_FIELD
                ),
            )
        )

        with pytest.raises(ConflictError):
            await services.nodes.move(group.id, template_workspace.id)
        with pytest.raises(ConflictError):
            await services.nodes.move(field.node.id, template.node.id)

        current_group = await services.nodes.get_by_id(group.id)
        current_field = await services.nodes.get_by_id(field.node.id)
        assert current_group is not None and current_group.parent_id == template.node.id
        assert current_field is not None and current_field.parent_id == group.id


class TestTemplateFieldValidation:
    async def test_validates_text_default_minimum_maximum_length_and_regex(
        self,
        services: ServiceFactory,
        create_template: TemplateFactory,
        template_workspace: NodeTypeType,
        string_field_type: FieldTypeType,
    ) -> None:
        template = await create_template(template_workspace.id)
        group = await services.nodes.create(
            CreateNodeInput(
                name="content",
                parent_id=template.node.id,
                node_type=NodeType.TEMPLATE_FIELD_GROUP,
            )
        )

        field = await services.template_fields.create(
            CreateTemplateFieldInput(
                field_type_id=string_field_type.id,
                node=CreateNodeInput(
                    name="title", parent_id=group.id, node_type=NodeType.TEMPLATE_FIELD
                ),
                default_value=cast(JSON, "Valid"),
                min_length=3,
                max_length=6,
                regex="^[A-Z][a-z]+$",
            )
        )
        assert field.default_value == "Valid"

        for index, value in enumerate(["Abc", "Abcdef"]):
            boundary_field = await services.template_fields.create(
                CreateTemplateFieldInput(
                    field_type_id=string_field_type.id,
                    node=CreateNodeInput(
                        name=f"boundary-{index}",
                        parent_id=group.id,
                        node_type=NodeType.TEMPLATE_FIELD,
                    ),
                    default_value=cast(JSON, value),
                    min_length=3,
                    max_length=6,
                    regex="^[A-Z][a-z]+$",
                )
            )
            assert boundary_field.default_value == value

        invalid_defaults = ["No", "TooLongValue", "lowercase"]
        for index, value in enumerate(invalid_defaults):
            with pytest.raises(ValidationError):
                await services.template_fields.create(
                    CreateTemplateFieldInput(
                        field_type_id=string_field_type.id,
                        node=CreateNodeInput(
                            name=f"invalid-{index}",
                            parent_id=group.id,
                            node_type=NodeType.TEMPLATE_FIELD,
                        ),
                        default_value=cast(JSON, value),
                        min_length=3,
                        max_length=6,
                        regex="^[A-Z][a-z]+$",
                    )
                )

        with pytest.raises(ValidationError):
            await services.template_fields.update(UpdateTemplateFieldInput(id=field.id, regex="^Z"))

    async def test_validates_numeric_default_minimum_maximum_and_regex(
        self,
        services: ServiceFactory,
        create_template: TemplateFactory,
        template_workspace: NodeTypeType,
        integer_field_type: FieldTypeType,
    ) -> None:
        template = await create_template(template_workspace.id)
        group = await services.nodes.create(
            CreateNodeInput(
                name="settings",
                parent_id=template.node.id,
                node_type=NodeType.TEMPLATE_FIELD_GROUP,
            )
        )

        field = await services.template_fields.create(
            CreateTemplateFieldInput(
                field_type_id=integer_field_type.id,
                node=CreateNodeInput(
                    name="retry-count", parent_id=group.id, node_type=NodeType.TEMPLATE_FIELD
                ),
                default_value=cast(JSON, 10),
                min_value=1,
                max_value=20,
                regex="^[0-9]+$",
            )
        )
        assert field.default_value == 10

        for index, value in enumerate([1, 20]):
            boundary_field = await services.template_fields.create(
                CreateTemplateFieldInput(
                    field_type_id=integer_field_type.id,
                    node=CreateNodeInput(
                        name=f"boundary-{index}",
                        parent_id=group.id,
                        node_type=NodeType.TEMPLATE_FIELD,
                    ),
                    default_value=cast(JSON, value),
                    min_value=1,
                    max_value=20,
                    regex="^[0-9]+$",
                )
            )
            assert boundary_field.default_value == value

        invalid_defaults = [-1, 21, "not-a-number"]
        for index, value in enumerate(invalid_defaults):
            with pytest.raises(ValidationError):
                await services.template_fields.create(
                    CreateTemplateFieldInput(
                        field_type_id=integer_field_type.id,
                        node=CreateNodeInput(
                            name=f"invalid-{index}",
                            parent_id=group.id,
                            node_type=NodeType.TEMPLATE_FIELD,
                        ),
                        default_value=cast(JSON, value),
                        min_value=1,
                        max_value=20,
                        regex="^[0-9]+$",
                    )
                )
