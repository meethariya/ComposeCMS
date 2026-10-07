from uuid import UUID

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel
from strawberry.scalars import JSON

from app.features.field_types.graphql import FieldTypeType


class PresentationBaseModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )


class PresentationFieldModel(PresentationBaseModel):
    id: UUID
    name: str
    display_name: str
    field_type: FieldTypeType
    value: JSON | None


class PresentationGroupModel(PresentationBaseModel):
    id: UUID
    name: str
    display_name: str
    fields: list["PresentationFieldModel"]


class PresentationContextModel(PresentationBaseModel):
    id: UUID
    groups: list["PresentationGroupModel"]


class PresentationRouteModel(PresentationBaseModel):
    id: UUID
    name: str
    path: str
    display_name: str


class PresentationRenderingModel(PresentationBaseModel):
    id: UUID
    node_id: UUID
    component_name: str
    datasource_template_id: UUID | None
    parameters_template_id: UUID | None


class PresentationPlacementDatasourceModel(PresentationBaseModel):
    id: UUID
    node_id: UUID
    display_name: str
    path: str
    groups: list["PresentationGroupModel"]


class PresentationPlacementModel(PresentationBaseModel):
    id: UUID
    rendering: PresentationRenderingModel
    datasource: PresentationPlacementDatasourceModel | None
    params: JSON | None
    placeholders: list["PresentationPlaceholderModel"]


class PresentationPlaceholderModel(PresentationBaseModel):
    id: UUID
    key: str
    placements: list["PresentationPlacementModel"]


class PresentationModel(PresentationBaseModel):
    context: PresentationContextModel
    route: PresentationRouteModel
    placeholders: list["PresentationPlaceholderModel"]
