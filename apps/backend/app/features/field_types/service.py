from uuid import UUID

from strawberry import UNSET

from app.core.exceptions import ValidationError
from app.core.validators import validate_node_name

from .graphql import CreateFieldTypeInput, FieldTypeType, UpdateFieldTypeInput
from .mapper import create_field_type_to_model, field_type_to_schema
from .repository import FieldTypeRepository


class FieldTypeService:
    def __init__(self, repository: FieldTypeRepository):
        self.repository = repository

    async def create(self, input: CreateFieldTypeInput) -> FieldTypeType:

        field_type = create_field_type_to_model(input)
        name = field_type.name.strip()
        if len(name) > 50:
            raise ValidationError("Name must be 50 characters or fewer.")
        field_type.name = validate_node_name(name)
        saved_field_type = await self.repository.create(field_type)
        await self.repository.db.commit()
        return field_type_to_schema(saved_field_type)

    async def get_by_id(self, field_type_id: UUID) -> FieldTypeType | None:
        field_type = await self.repository.get_by_id(field_type_id)

        if not field_type:
            return None

        return field_type_to_schema(field_type)

    async def get_all(self) -> list[FieldTypeType]:
        field_types = await self.repository.get_all()
        return [field_type_to_schema(field_type) for field_type in field_types]

    async def update(
        self, field_type_id: UUID, input: UpdateFieldTypeInput
    ) -> FieldTypeType | None:
        field_type = await self.repository.get_by_id(field_type_id)

        if not field_type:
            return None

        if input.name is not UNSET and input.name is not None:
            name = input.name.strip()
            if len(name) > 50:
                raise ValidationError("Name must be 50 characters or fewer.")
            field_type.name = validate_node_name(name)

        if input.display_name is not UNSET:
            field_type.display_name = input.display_name or field_type.name

        if input.description is not UNSET:
            field_type.description = input.description

        if input.storage_type is not UNSET and input.storage_type is not None:
            field_type.storage_type = input.storage_type

        updated_field_type = await self.repository.update(field_type)
        await self.repository.db.commit()
        return field_type_to_schema(updated_field_type)

    async def delete(self, field_type_id: UUID) -> bool:
        field_type = await self.repository.get_by_id(field_type_id)

        if not field_type:
            return False

        await self.repository.delete(field_type)
        await self.repository.db.commit()
        return True
