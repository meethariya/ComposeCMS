from typing import Annotated, NewType

import strawberry
from fastapi.encoders import jsonable_encoder
from strawberry.scalars import JSON

from .models import (
    PresentationModel,
    PresentationPlaceholderModel,
    PresentationPlacementDatasourceModel,
    PresentationPlacementModel,
    PresentationRenderingModel,
)

PresentationJSON = NewType("PresentationJSON", PresentationModel)

presentation_json_scalar = strawberry.scalar(
    name="PresentationJSON",
    description="Complete presentation document.",
    serialize=lambda value: jsonable_encoder(value, by_alias=True, sqlalchemy_safe=True),
    parse_value=lambda value: value,
)


@strawberry.experimental.pydantic.type(PresentationRenderingModel, all_fields=True)
class PresentationRendering:
    pass


@strawberry.experimental.pydantic.type(PresentationPlacementDatasourceModel, all_fields=True)
class PresentationPlacementDatasource:
    pass


@strawberry.experimental.pydantic.type(PresentationPlacementModel, all_fields=True)
class PresentationPlacement:
    placeholders: list[
        Annotated["PresentationPlaceholder", strawberry.lazy("app.features.presentation.graphql")]
    ]
    params: JSON | None


@strawberry.experimental.pydantic.type(PresentationPlaceholderModel, all_fields=True)
class PresentationPlaceholder:
    pass


@strawberry.experimental.pydantic.type(PresentationModel, all_fields=True)
class Presentation:
    pass
