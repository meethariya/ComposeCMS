import strawberry
from uuid import UUID
from strawberry.types import Info
from typing import TYPE_CHECKING, List

from .graphql import (
    TemplateType,
    CreateTemplateInput,
    UpdateTemplateInput,
    TemplateFieldType,
    CreateTemplateFieldInput,
    UpdateTemplateFieldInput,
    FieldTypeType,
    CreateFieldTypeInput,
    UpdateFieldTypeInput,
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
        template_id: UUID | None = None,
        node_id: UUID | None = None,
        path: str | None = None
    ) -> TemplateType | None:
        if node_id is None and path is None and template_id is None:
            raise ValueError("Either Node ID or Path or Template ID  must be provided.")
        if node_id is not None and path is not None and template_id is None:
            raise ValueError("Provide either Node ID, Path or Template ID only, not all.")

        if node_id is not None and path is not None:
            raise ValueError("Provide either Node ID or Path only, not both.")
        if node_id is not None and template_id is not None:
            raise ValueError("Provide either Node ID or Template ID only, not both.")
        if template_id is not None and path is not None:
            raise ValueError("Provide either Template ID or Path only, not both.")

        if node_id is not None:
            return await info.context.services.templates.get_by_node_id(node_id)
        elif template_id is not None:
            return await info.context.services.templates.get_by_id(template_id)
        elif path is not None:
            return await info.context.services.templates.get_by_path(path)
        else:
            return None


@strawberry.type
class TemplateFieldQuery:

    @strawberry.field
    async def template_fields(self, info: Info["Context"]) -> list[TemplateFieldType]:
        return await info.context.services.template_fields.get_all()

    @strawberry.field
    async def template_field(
        self,
        info: Info["Context"],
        template_field_id: UUID | None = None,
        node_id: UUID | None = None,
        path: str | None = None
    ) -> TemplateFieldType | None:
        if node_id is None and path is None and template_field_id is None:
            raise ValueError("Either Node ID or Path or Template Field ID  must be provided.")
        if node_id is not None and path is not None and template_field_id is None:
            raise ValueError("Provide either Node ID, Path or Template Field ID only, not all.")

        if node_id is not None and path is not None:
            raise ValueError("Provide either Node ID or Path only, not both.")
        if node_id is not None and template_field_id is not None:
            raise ValueError("Provide either Node ID or Template Field ID only, not both.")
        if template_field_id is not None and path is not None:
            raise ValueError("Provide either Template Field ID or Path only, not both.")

        if node_id is not None:
            return await info.context.services.template_fields.get_by_node_id(node_id)
        elif template_field_id is not None:
            return await info.context.services.template_fields.get_by_id(template_field_id)
        elif path is not None:
            return await info.context.services.template_fields.get_by_path(path)
        else:
            return None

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
        input: CreateTemplateInput
    ) -> TemplateType:
        return await info.context.services.templates.create(input)

    @strawberry.mutation
    async def update_template(
        self,
        info: Info["Context"],
        id: UUID,
        input: UpdateTemplateInput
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

    @strawberry.mutation
    async def remove_base_template(self, info: Info["Context"], template_id: UUID, base_template_ids: List[UUID]) -> bool:
        return await info.context.services.templates.remove_base_template(template_id, base_template_ids)


@strawberry.type
class TemplateFieldMutation:

    @strawberry.mutation
    async def create_template_field(
        self,
        info: Info["Context"],
        input: CreateTemplateFieldInput,
    ) -> TemplateFieldType:
        return await info.context.services.template_fields.create(input)

    @strawberry.mutation
    async def update_template_field(
        self,
        info: Info["Context"],
        input: UpdateTemplateFieldInput,
    ) -> TemplateFieldType | None:
        return await info.context.services.template_fields.update(input)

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
        input: CreateFieldTypeInput,
    ) -> FieldTypeType:
        return await info.context.services.field_types.create(input)

    @strawberry.mutation
    async def update_field_type(
        self,
        info: Info["Context"],
        id: UUID,
        input: UpdateFieldTypeInput,
    ) -> FieldTypeType | None:
        return await info.context.services.field_types.update(id, input)

    @strawberry.mutation
    async def delete_field_type(
        self,
        info: Info["Context"],
        id: UUID,
    ) -> bool:
        return await info.context.services.field_types.delete(id)
