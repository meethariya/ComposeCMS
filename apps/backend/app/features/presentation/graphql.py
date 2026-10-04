from typing import TYPE_CHECKING, Annotated

import strawberry
from uuid import UUID
from strawberry.scalars import JSON

from app.core.exceptions import NotFoundError

if TYPE_CHECKING:
    from app.graphql.context import Context
    from app.features.items.graphql import ItemType, ItemFieldGroup
    from app.features.rendering.graphql import RenderingType
    from app.features.nodes.graphql import NodeTypeType

@strawberry.type
class PresentationContext:
    id: UUID
    node: Annotated["NodeTypeType", strawberry.lazy("app.features.nodes.graphql")]
    groups: list[Annotated["ItemFieldGroup", strawberry.lazy("app.features.items.graphql")]]

@strawberry.type
class PresentationRoute:
    id: UUID
    name: str
    path: str
    display_name: str

@strawberry.type
class PresentationRendering:
    id: UUID

    component_name: str
    @strawberry.field
    async def rendering(
        self,
        info: strawberry.Info["Context"]
    ) -> Annotated["RenderingType", strawberry.lazy("app.features.rendering.graphql")]:
        rendering =  await info.context.services.rendering.get_by_component_name(self.component_name)
        if rendering is None:
            raise NotFoundError("Rendering not found", field=self.component_name)
        return rendering

    datasource: Annotated["ItemType", strawberry.lazy("app.features.items.graphql")] | None
    params: JSON | None
    placeholders: list["PresentationPlaceholder"]

@strawberry.type
class PresentationPlaceholder:
    id: UUID
    key: str
    renderings: list["PresentationRendering"]

@strawberry.type
class Presentation:
    context: "PresentationContext"
    route: "PresentationRoute"
    placeholders: list["PresentationPlaceholder"]
