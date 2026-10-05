from collections.abc import AsyncIterator, Awaitable, Callable
from typing import Any
from uuid import UUID, uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.field_types.base import NodeType, StorageType
from app.features.field_types.graphql import CreateFieldTypeInput, FieldTypeType
from app.features.items.graphql import ItemInput, ItemType
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType
from app.features.templates.graphql import CreateTemplateFieldInput, TemplateFieldType, TemplateType
from app.graphql.services import ServiceFactory


@pytest.fixture
async def item_workspace(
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
def create_item(services: ServiceFactory) -> Callable[[UUID, UUID], Awaitable[ItemType]]:
    async def create(parent_id: UUID, template_id: UUID) -> ItemType:
        return await services.items.create(
            ItemInput(
                node=CreateNodeInput(
                    name=f"item-{uuid4().hex}", parent_id=parent_id, node_type=NodeType.ITEM
                ),
                template_id=template_id,
            )
        )

    return create


@pytest.fixture
def create_item_template(services: ServiceFactory) -> Callable[[UUID], Awaitable[TemplateType]]:
    async def create(parent_id: UUID) -> TemplateType:
        return await services.templates.create(
            CreateNodeInput(name=f"template-{uuid4().hex}", parent_id=parent_id)
        )

    return create


@pytest.fixture
async def string_field_type(services: ServiceFactory) -> FieldTypeType:
    return await services.field_types.create(
        CreateFieldTypeInput(name=f"test_string_{uuid4().hex}", storage_type=StorageType.STRING)
    )


@pytest.fixture
def create_template_field(
    services: ServiceFactory,
) -> Callable[..., Awaitable[TemplateFieldType]]:
    async def create(
        group_id: UUID, field_type_id: UUID, name: str = "title", **kwargs: Any
    ) -> TemplateFieldType:
        return await services.template_fields.create(
            CreateTemplateFieldInput(
                field_type_id=field_type_id,
                node=CreateNodeInput(
                    name=name, parent_id=group_id, node_type=NodeType.TEMPLATE_FIELD
                ),
                **kwargs,
            )
        )

    return create
