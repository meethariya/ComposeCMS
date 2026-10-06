from typing import TYPE_CHECKING, Annotated, NewType
from uuid import UUID

import strawberry
from fastapi.encoders import jsonable_encoder
from strawberry.scalars import JSON

if TYPE_CHECKING:
    from app.features.field_types.graphql import FieldTypeType


@strawberry.type
class PresentationField:
    id: UUID
    name: str
    display_name: str
    field_type: Annotated["FieldTypeType", strawberry.lazy("app.features.field_types.graphql")]
    value: JSON | None


@strawberry.type
class PresentationGroup:
    id: UUID
    name: str
    display_name: str
    fields: list["PresentationField"]


@strawberry.type
class PresentationContext:
    id: UUID
    groups: list["PresentationGroup"]


@strawberry.type
class PresentationRoute:
    id: UUID
    name: str
    path: str
    display_name: str


@strawberry.type
class PresentationRendering:
    id: UUID
    node_id: UUID
    component_name: str
    datasource_template_id: UUID | None
    parameters_template_id: UUID | None


@strawberry.type
class PresentationPlacementDatasource:
    id: UUID
    node_id: UUID
    groups: list["PresentationGroup"]


@strawberry.type
class PresentationPlacement:
    id: UUID
    rendering: PresentationRendering

    datasource: PresentationPlacementDatasource | None
    params: JSON | None
    placeholders: list["PresentationPlaceholder"]


@strawberry.type
class PresentationPlaceholder:
    id: UUID
    key: str
    placements: list["PresentationPlacement"]


@strawberry.type
class Presentation:
    context: PresentationContext
    route: PresentationRoute
    placeholders: list["PresentationPlaceholder"]


PresentationJSON = NewType("PresentationJSON", Presentation)

presentation_json_scalar = strawberry.scalar(
    name="PresentationJSON",
    description="Complete presentation document.",
    serialize=jsonable_encoder,
    parse_value=lambda value: value,
)
