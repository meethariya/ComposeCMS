from collections.abc import Awaitable, Callable
from uuid import uuid4

import pytest
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import ValidationError
from app.core.field_types.base import StorageType
from app.features.field_types.graphql import FieldTypeType, UpdateFieldTypeInput
from app.graphql.services import ServiceFactory

FieldTypeFactory = Callable[..., Awaitable[FieldTypeType]]


class TestCreateFieldType:
    async def test_creates_field_type_with_defaults(
        self, services: ServiceFactory, create_field_type: FieldTypeFactory
    ) -> None:
        field_type = await create_field_type(name=f"plain-{uuid4().hex}")

        assert field_type.name.startswith("plain-")
        assert field_type.display_name == field_type.name
        assert field_type.description is None
        assert field_type.storage_type == StorageType.STRING

        persisted = await services.field_types.get_by_id(field_type.id)
        assert persisted == field_type

    async def test_creates_field_type_with_all_values(
        self, create_field_type: FieldTypeFactory
    ) -> None:
        field_type = await create_field_type(
            name=f"rich-{uuid4().hex}",
            display_name="Rich Text",
            description="Stores formatted content.",
            storage_type=StorageType.JSON,
        )

        assert field_type.display_name == "Rich Text"
        assert field_type.description == "Stores formatted content."
        assert field_type.storage_type == StorageType.JSON

    @pytest.mark.parametrize("storage_type", list(StorageType))
    async def test_persists_every_supported_storage_type(
        self, create_field_type: FieldTypeFactory, storage_type: StorageType
    ) -> None:
        field_type = await create_field_type(storage_type=storage_type)

        assert field_type.storage_type == storage_type

    async def test_rejects_duplicate_name(self, create_field_type: FieldTypeFactory) -> None:
        field_type = await create_field_type()

        with pytest.raises(IntegrityError):
            await create_field_type(name=field_type.name)


class TestGetFieldType:
    async def test_get_by_id_returns_none_for_missing_field_type(
        self, services: ServiceFactory
    ) -> None:
        assert await services.field_types.get_by_id(uuid4()) is None

    async def test_get_all_includes_created_field_types(
        self, services: ServiceFactory, create_field_type: FieldTypeFactory
    ) -> None:
        first = await create_field_type()
        second = await create_field_type()

        result = await services.field_types.get_all()

        assert {first.id, second.id} <= {field_type.id for field_type in result}


class TestUpdateFieldType:
    async def test_updates_all_fields(
        self, services: ServiceFactory, create_field_type: FieldTypeFactory
    ) -> None:
        field_type = await create_field_type(description="Before")
        new_name = f"renamed-{uuid4().hex}"

        updated = await services.field_types.update(
            field_type.id,
            UpdateFieldTypeInput(
                name=new_name,
                display_name="Updated display name",
                description="After",
                storage_type=StorageType.INTEGER,
            ),
        )

        assert updated is not None
        assert updated.id == field_type.id
        assert updated.name == new_name
        assert updated.display_name == "Updated display name"
        assert updated.description == "After"
        assert updated.storage_type == StorageType.INTEGER

    async def test_unset_fields_are_preserved(
        self, services: ServiceFactory, create_field_type: FieldTypeFactory
    ) -> None:
        field_type = await create_field_type(
            display_name="Original label",
            description="Original description",
            storage_type=StorageType.FLOAT,
        )

        updated = await services.field_types.update(field_type.id, UpdateFieldTypeInput())

        assert updated is not None
        assert updated.name == field_type.name
        assert updated.display_name == "Original label"
        assert updated.description == "Original description"
        assert updated.storage_type == StorageType.FLOAT

    async def test_null_optional_values_do_not_clear_name_or_storage_type(
        self, services: ServiceFactory, create_field_type: FieldTypeFactory
    ) -> None:
        field_type = await create_field_type(storage_type=StorageType.BOOLEAN)

        updated = await services.field_types.update(
            field_type.id,
            UpdateFieldTypeInput(name=None, display_name=None, storage_type=None),
        )

        assert updated is not None
        assert updated.name == field_type.name
        assert updated.display_name == field_type.name
        assert updated.storage_type == StorageType.BOOLEAN

    async def test_null_display_name_resets_it_to_current_name(
        self, services: ServiceFactory, create_field_type: FieldTypeFactory
    ) -> None:
        field_type = await create_field_type(display_name="Friendly name")

        updated = await services.field_types.update(
            field_type.id, UpdateFieldTypeInput(display_name=None)
        )

        assert updated is not None
        assert updated.display_name == field_type.name

    async def test_null_description_clears_it(
        self, services: ServiceFactory, create_field_type: FieldTypeFactory
    ) -> None:
        field_type = await create_field_type(description="Description")

        updated = await services.field_types.update(
            field_type.id, UpdateFieldTypeInput(description=None)
        )

        assert updated is not None
        assert updated.description is None

    @pytest.mark.parametrize("name", ["", "Not a valid name", "a" * 51])
    async def test_rejects_invalid_name(
        self, services: ServiceFactory, create_field_type: FieldTypeFactory, name: str
    ) -> None:
        field_type = await create_field_type()

        with pytest.raises(ValidationError):
            await services.field_types.update(field_type.id, UpdateFieldTypeInput(name=name))

    async def test_normalizes_name_whitespace(
        self, services: ServiceFactory, create_field_type: FieldTypeFactory
    ) -> None:
        field_type = await create_field_type()

        updated = await services.field_types.update(
            field_type.id, UpdateFieldTypeInput(name="  normalized-name  ")
        )

        assert updated is not None
        assert updated.name == "normalized-name"

    async def test_returns_none_for_missing_field_type(self, services: ServiceFactory) -> None:
        assert await services.field_types.update(uuid4(), UpdateFieldTypeInput()) is None


class TestDeleteFieldType:
    async def test_deletes_field_type(
        self, services: ServiceFactory, create_field_type: FieldTypeFactory
    ) -> None:
        field_type = await create_field_type()

        assert await services.field_types.delete(field_type.id) is True
        assert await services.field_types.get_by_id(field_type.id) is None

    async def test_returns_false_for_missing_field_type(self, services: ServiceFactory) -> None:
        assert await services.field_types.delete(uuid4()) is False
