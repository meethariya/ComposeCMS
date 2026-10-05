from collections.abc import AsyncIterator, Awaitable, Callable
from uuid import UUID, uuid4

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.field_types.base import StorageType
from app.features.field_types.graphql import CreateFieldTypeInput, FieldTypeType
from app.graphql.services import ServiceFactory

FieldTypeFactory = Callable[..., Awaitable[FieldTypeType]]


@pytest.fixture
async def create_field_type(
    services: ServiceFactory, db_session: AsyncSession
) -> AsyncIterator[FieldTypeFactory]:
    created_ids: list[UUID] = []

    async def create(
        *,
        name: str | None = None,
        display_name: str | None = None,
        description: str | None = None,
        storage_type: StorageType = StorageType.STRING,
    ) -> FieldTypeType:
        field_type = await services.field_types.create(
            CreateFieldTypeInput(
                name=name or f"test-field-type-{uuid4().hex}",
                display_name=display_name,
                description=description,
                storage_type=storage_type,
            )
        )
        created_ids.append(field_type.id)
        return field_type

    try:
        yield create
    finally:
        await db_session.rollback()
        for field_type_id in created_ids:
            await services.field_types.delete(field_type_id)
