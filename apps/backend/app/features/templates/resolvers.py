import strawberry
from uuid import UUID
from strawberry.types import Info
from typing import TYPE_CHECKING

from .graphql import (
    TemplateDesignerInput,
    TemplateType,
    UpdateTemplateInput,
    TemplateFieldType,
    CreateTemplateFieldInput,
    UpdateTemplateFieldInput
)
from app.features.nodes.graphql import CreateNodeInput
from app.core.exceptions import ValidationError

if TYPE_CHECKING:
    from app.graphql import Context

@strawberry.type
class TemplateQuery:

    @strawberry.field
    async def template(
        self,
        info: Info["Context"],
        template_id: UUID | None = None,
        node_id: UUID | None = None,
        path: str | None = None
    ) -> TemplateType | None:
        if node_id is None and path is None and template_id is None:
            raise ValidationError("Either Node ID or Path or Template ID  must be provided.")
        if node_id is not None and path is not None and template_id is None:
            raise ValidationError("Provide either Node ID, Path or Template ID only, not all.")

        if node_id is not None and path is not None:
            raise ValidationError("Provide either Node ID or Path only, not both.")
        if node_id is not None and template_id is not None:
            raise ValidationError("Provide either Node ID or Template ID only, not both.")
        if template_id is not None and path is not None:
            raise ValidationError("Provide either Template ID or Path only, not both.")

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
    async def template_field(
        self,
        info: Info["Context"],
        template_field_id: UUID | None = None,
        node_id: UUID | None = None,
        path: str | None = None
    ) -> TemplateFieldType | None:
        if node_id is None and path is None and template_field_id is None:
            raise ValidationError("Either Node ID or Path or Template Field ID  must be provided.")
        if node_id is not None and path is not None and template_field_id is None:
            raise ValidationError("Provide either Node ID, Path or Template Field ID only, not all.")

        if node_id is not None and path is not None:
            raise ValidationError("Provide either Node ID or Path only, not both.")
        if node_id is not None and template_field_id is not None:
            raise ValidationError("Provide either Node ID or Template Field ID only, not both.")
        if template_field_id is not None and path is not None:
            raise ValidationError("Provide either Template Field ID or Path only, not both.")

        if node_id is not None:
            return await info.context.services.template_fields.get_by_node_id(node_id)
        elif template_field_id is not None:
            return await info.context.services.template_fields.get_by_id(template_field_id)
        elif path is not None:
            return await info.context.services.template_fields.get_by_path(path)
        else:
            return None


@strawberry.type
class TemplateMutation:

    @strawberry.mutation
    async def create_template(
        self,
        info: Info["Context"],
        input: CreateNodeInput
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
    async def template_designer(
        self,
        info: Info["Context"],
        input: TemplateDesignerInput
    ) -> TemplateType:
        return await info.context.services.templates.template_designer(input)

    @strawberry.mutation
    async def delete_template(
        self,
        info: Info["Context"],
        id: UUID
    ) -> bool:
        return await info.context.services.templates.delete(id)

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
