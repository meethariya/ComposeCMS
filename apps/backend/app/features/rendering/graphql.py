from datetime import datetime
from typing import TYPE_CHECKING, Annotated
from uuid import UUID

import strawberry
from strawberry import Info

from app.core.exceptions import NotFoundError
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType, UpdateNodeInput
from app.features.templates.graphql import TemplateType

if TYPE_CHECKING:
    from app.features.placeholder.graphql import PlaceholderType
    from app.graphql import Context


@strawberry.type(name="Rendering")
class RenderingType:
    id: UUID

    node_id: UUID
    node: NodeTypeType

    component_name: str

    datasource_template_id: UUID | None

    @strawberry.field
    async def datasource_template(self, info: Info["Context"]) -> "TemplateType | None":
        if self.datasource_template_id is None:
            return None

        template = await info.context.services.templates.get_by_id(self.datasource_template_id)
        if not template:
            raise NotFoundError("Template not found", field="template")
        return template

    parameters_template_id: UUID | None

    @strawberry.field
    async def parameters_template(self, info: Info["Context"]) -> "TemplateType | None":
        if self.parameters_template_id is None:
            return None

        template = await info.context.services.templates.get_by_id(self.parameters_template_id)
        if not template:
            raise NotFoundError("Template not found", field="template")
        return template

    @strawberry.field
    async def placeholders(
        self,
        info: Info["Context"],
    ) -> list[Annotated["PlaceholderType", strawberry.lazy("app.features.placeholder.graphql")]]:
        return await info.context.services.rendering.get_placeholders(self.id)

    created_at: datetime
    updated_at: datetime


@strawberry.input
class CreateRenderingInput:
    node: "CreateNodeInput"
    component_name: str
    datasource_template_id: UUID | None = strawberry.UNSET
    parameters_template_id: UUID | None = strawberry.UNSET


@strawberry.input
class UpdateRenderingInput:
    node: "UpdateNodeInput | None" = strawberry.UNSET
    component_name: str | None = strawberry.UNSET
    datasource_template_id: UUID | None = strawberry.UNSET
    parameters_template_id: UUID | None = strawberry.UNSET

    placeholder_ids: list[UUID] | None = strawberry.UNSET
