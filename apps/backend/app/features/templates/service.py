import re
from uuid import UUID
from typing import TYPE_CHECKING
from sqlalchemy.orm import selectinload

from app.core import validate_node_name, validate_field_value
from app.core.field_types.base import ValidationConfig

from .models import TemplateField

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

from .models import Template, TemplateBaseTemplates

if TYPE_CHECKING:
    from app.features.nodes import Node

class TemplateService:

    def __init__(self, repository: TemplateRepository):
        self.repository = repository

    async def create(self, input: TemplateInput) -> TemplateType:
        validate_node_name(input.name)
        template = template_to_model(input)
        saved_template = await self.repository.create(template)
        await self.repository.db.commit()
        # to avoid returning fields when creating a template, we set the fields to an empty list
        await self.repository.db.refresh(saved_template, ["fields"])

        return template_to_schema(saved_template)

    async def get_by_id(self, template_id: UUID) -> TemplateType | None:
        template = await self.repository.get_by_id(
            template_id,
            selectinload(Template.fields),
            selectinload(Template.base_templates)
        )

        if not template:
            return None

        return template_to_schema(template)

    async def get_base_templates(self, template_id: UUID) -> list[TemplateType]:
        template = await self.repository.get_by_id(
            template_id,
            selectinload(Template.base_templates)
        )

        if not template:
            return []

        return [template_to_schema(base_template) for base_template in template.base_templates]

    async def get_all(self) -> list[TemplateType]:
        templates = await self.repository.get_all(
            selectinload(Template.fields),
            selectinload(Template.base_templates)
        )
        return [template_to_schema(template) for template in templates]

    async def get_all_fields(self, template_id: UUID) -> list[TemplateFieldType]:
        fields = await self.repository.get_all_inherited_fields(template_id)
        return [template_field_to_schema(field) for field in fields]

    async def update(self, template_id: UUID, input: TemplateInput) -> TemplateType | None:
        template = await self.repository.get_by_id(template_id)

        if not template:
            return None

        if input.name is not None:
            validate_node_name(input.name)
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

    async def add_base_template(self, template_id: UUID, base_template_ids: list[UUID]) -> bool:
        template = await self.repository.get_by_id(template_id, selectinload(Template.base_templates))

        if not template:
            return False

        base_templates = await self.repository.get_by_ids(base_template_ids)

        if not base_templates or len(base_templates) != len(base_template_ids):
            return False

        for base in base_templates:
            # Explicitly create the link row
            link = TemplateBaseTemplates(
                template_id=template.id,
                base_template_id=base.id
            )
            self.repository.db.add(link)

        await self.repository.db.commit()
        return True

    async def copy(self, original_node_id: UUID, new_node: Node) -> None:
        pass


class TemplateFieldService:

    def __init__(self, repository: TemplateFieldRepository, field_type_repository: FieldTypeRepository):
        self.repository = repository
        self.field_type_repository = field_type_repository

    async def _validated_default_value(self, template_field: TemplateField):
        field_type = await self.field_type_repository.get_by_id(template_field.field_type_id)
        if not field_type:
            raise ValueError("Invalid field type")

        config = ValidationConfig(
            required=template_field.is_required,
            min_length=template_field.min_length,
            max_length=template_field.max_length,
            min_value=template_field.min_value,
            max_value=template_field.max_value,
            regex=template_field.regex
        )
        field_value = validate_field_value(field_type.name, template_field.default_value, field_type.storage_type, config)
        return field_value

    def _valdiate_regex(self, regex_value: str | None) -> None:
        # Validate provided regex to ensure it's a valid pattern before persisting
        if not regex_value:
            return

        try:
            re.compile(regex_value)
        except re.error as e:
            raise ValueError(f"Invalid regex provided: {e}")

    async def create(self, input: TemplateFieldInput) -> TemplateFieldType:
        validate_node_name(input.name)
        self._valdiate_regex(input.regex)

        template_field = template_field_to_model(input)

        # validate default value
        template_field.default_value = await self._validated_default_value(template_field)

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

    async def get_by_template_id(self, template_id: UUID) -> list[TemplateFieldType]:
        template_fields = await self.repository.get_by_template_id(template_id)
        return [template_field_to_schema(template_field) for template_field in template_fields]

    async def update(self, template_field_id: UUID, input: TemplateFieldInput) -> TemplateFieldType | None:
        template_field = await self.repository.get_by_id(template_field_id)

        if not template_field:
            return None

        validate_node_name(input.name)
        for field_name in (
            "name",
            "description",
            "source",
            "default_value",
            "sort_order",
            "is_shared",
            "is_unversioned",
            "is_required",
            "min_length",
            "max_length",
            "min_value",
            "max_value",
        ):
            value = getattr(input, field_name, None)
            if value is not None:
                setattr(template_field, field_name, value)

        if template_field.regex != input.regex:
            self._valdiate_regex(input.regex)
            template_field.regex = input.regex

        if input.field_type_id is not None:
            template_field.field_type_id = input.field_type_id

        # validate default value
        template_field.default_value = await self._validated_default_value(template_field)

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

        if input.display_name is not None and input.display_name != field_type.display_name:
            field_type.display_name = input.display_name

        field_type.description = input.description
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
