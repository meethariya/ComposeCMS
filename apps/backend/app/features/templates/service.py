from uuid import UUID

from .graphql import (
    FieldTypeInput,
    FieldTypeType,
    TemplateFieldInput,
    TemplateFieldType,
    TemplateInput,
    TemplateType,
)
from .mapper import (
    field_type_to_model,
    field_type_to_schema,
    template_field_to_model,
    template_field_to_schema,
    template_to_model,
    template_to_schema,
)
from .repository import (
    FieldTypeRepository,
    TemplateFieldRepository,
    TemplateRepository,
)


class TemplateService:

    def __init__(self, repository: TemplateRepository):
        self.repository = repository

    async def create(self, input: TemplateInput) -> TemplateType:
        template = template_to_model(input)
        saved_template = await self.repository.create(template)
        await self.repository.db.commit()
        return template_to_schema(saved_template)

    async def get_by_id(self, template_id: UUID) -> TemplateType | None:
        template = await self.repository.get_by_id(template_id)

        if not template:
            return None

        return template_to_schema(template)

    async def get_all(self) -> list[TemplateType]:
        templates = await self.repository.get_all()
        return [template_to_schema(template) for template in templates]

    async def update(self, template_id: UUID, input: TemplateInput) -> TemplateType | None:
        template = await self.repository.get_by_id(template_id)

        if not template:
            return None

        if input.name is not None:
            template.name = input.name
        if input.description is not None:
            template.description = input.description

        updated_template = await self.repository.update(template)
        await self.repository.db.commit()
        return template_to_schema(updated_template)

    async def delete(self, template_id: UUID) -> bool:
        template = await self.repository.get_by_id(template_id)

        if not template:
            return False

        await self.repository.delete(template)
        await self.repository.db.commit()
        return True


class TemplateFieldService:

    def __init__(self, repository: TemplateFieldRepository):
        self.repository = repository

    async def create(self, input: TemplateFieldInput) -> TemplateFieldType:
        template_field = template_field_to_model(input)
        saved_template_field = await self.repository.create(template_field)
        await self.repository.db.commit()
        return template_field_to_schema(saved_template_field)

    async def get_by_id(self, template_field_id: UUID) -> TemplateFieldType | None:
        template_field = await self.repository.get_by_id(template_field_id)

        if not template_field:
            return None

        return template_field_to_schema(template_field)

    async def get_all(self) -> list[TemplateFieldType]:
        template_fields = await self.repository.get_all()
        return [template_field_to_schema(template_field) for template_field in template_fields]

    async def update(self, template_field_id: UUID, input: TemplateFieldInput) -> TemplateFieldType | None:
        template_field = await self.repository.get_by_id(template_field_id)

        if not template_field:
            return None

        for field_name in (
            "name",
            "description",
            "source",
            "default_value",
            "sort_order",
            "is_required",
            "is_shared",
            "is_unversioned",
        ):
            value = getattr(input, field_name, None)
            if value is not None:
                setattr(template_field, field_name, value)

        if input.field_type_id is not None:
            template_field.field_type_id = input.field_type_id

        updated_template_field = await self.repository.update(template_field)
        await self.repository.db.commit()
        return template_field_to_schema(updated_template_field)

    async def delete(self, template_field_id: UUID) -> bool:
        template_field = await self.repository.get_by_id(template_field_id)

        if not template_field:
            return False

        await self.repository.delete(template_field)
        await self.repository.db.commit()
        return True


class FieldTypeService:

    def __init__(self, repository: FieldTypeRepository):
        self.repository = repository

    async def create(self, input: FieldTypeInput) -> FieldTypeType:
        field_type = field_type_to_model(input)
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

    async def update(self, field_type_id: UUID, input: FieldTypeInput) -> FieldTypeType | None:
        field_type = await self.repository.get_by_id(field_type_id)

        if not field_type:
            return None

        if input.name is not None:
            field_type.name = input.name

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
