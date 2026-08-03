import strawberry
from uuid import UUID
from strawberry.types import Info
from typing import TYPE_CHECKING, List

from .graphql import (
    TemplateType,
    TemplateInput,
    TemplateFieldType,
    TemplateFieldInput,
    FieldTypeType,
    FieldTypeInput,
)

if TYPE_CHECKING:
    from app.graphql import Context

@strawberry.type
class TemplateQuery:

    @strawberry.field
    async def templates(self, info: Info["Context"]) -> list[TemplateType]:
        return await info.context.services.templates.get_all()

    @strawberry.field
    async def template(
        self,
        info: Info["Context"],
        id: UUID
    ) -> TemplateType | None:
        return await info.context.services.templates.get_by_id(id)


@strawberry.type
class TemplateFieldQuery:

    @strawberry.field
    async def template_fields(self, info: Info["Context"]) -> list[TemplateFieldType]:
        return await info.context.services.template_fields.get_all()

    @strawberry.field
    async def template_field(
        self,
        info: Info["Context"],
        id: UUID,
    ) -> TemplateFieldType | None:
        return await info.context.services.template_fields.get_by_id(id)


@strawberry.type
class FieldTypeQuery:

    @strawberry.field
    async def field_types(self, info: Info["Context"]) -> list[FieldTypeType]:
        return await info.context.services.field_types.get_all()

    @strawberry.field
    async def field_type(
        self,
        info: Info["Context"],
        id: UUID,
    ) -> FieldTypeType | None:
        return await info.context.services.field_types.get_by_id(id)


@strawberry.type
class TemplateMutation:

    @strawberry.mutation
    async def create_template(
        self,
        info: Info["Context"],
        input: TemplateInput
    ) -> TemplateType:
        return await info.context.services.templates.create(input)

    @strawberry.mutation
    async def update_template(
        self,
        info: Info["Context"],
        id: UUID,
        input: TemplateInput
    ) -> TemplateType | None:
        return await info.context.services.templates.update(id, input)

    @strawberry.mutation
    async def delete_template(
        self,
        info: Info["Context"],
        id: UUID
    ) -> bool:
        return await info.context.services.templates.delete(id)

    @strawberry.mutation
    async def add_base_template(self, info: Info["Context"], template_id: UUID, base_template_ids: List[UUID]) -> bool:
        return await info.context.services.templates.add_base_template(template_id, base_template_ids)


@strawberry.type
class TemplateFieldMutation:

    @strawberry.mutation
    async def create_template_field(
        self,
        info: Info["Context"],
        input: TemplateFieldInput,
    ) -> TemplateFieldType:
        return await info.context.services.template_fields.create(input)

    @strawberry.mutation
    async def update_template_field(
        self,
        info: Info["Context"],
        id: UUID,
        input: TemplateFieldInput,
    ) -> TemplateFieldType | None:
        return await info.context.services.template_fields.update(id, input)

    @strawberry.mutation
    async def delete_template_field(
        self,
        info: Info["Context"],
        id: UUID,
    ) -> bool:
        return await info.context.services.template_fields.delete(id)


@strawberry.type
class FieldTypeMutation:

    @strawberry.mutation
    async def create_field_type(
        self,
        info: Info["Context"],
        input: FieldTypeInput,
    ) -> FieldTypeType:
        return await info.context.services.field_types.create(input)

    @strawberry.mutation
    async def update_field_type(
        self,
        info: Info["Context"],
        id: UUID,
        input: FieldTypeInput,
    ) -> FieldTypeType | None:
        return await info.context.services.field_types.update(id, input)

    @strawberry.mutation
    async def delete_field_type(
        self,
        info: Info["Context"],
        id: UUID,
    ) -> bool:
        return await info.context.services.field_types.delete(id)
