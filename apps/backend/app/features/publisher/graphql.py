from datetime import datetime
from typing import Annotated, NewType
from uuid import UUID

import strawberry
from fastapi.encoders import jsonable_encoder
from strawberry.scalars import JSON

from .pydantic_models import (
    ComponentModel,
    ItemDatasourceModel,
    ItemFieldModel,
    PageContextModel,
    PageModel,
    PagePlaceholderModel,
    PageRouteModel,
    PageTemplateModel,
)


@strawberry.experimental.pydantic.type(ItemFieldModel, all_fields=True)
class ItemField:
    value: JSON | None


@strawberry.experimental.pydantic.type(PageTemplateModel, all_fields=True)
class PageTemplate:
    pass


@strawberry.experimental.pydantic.type(PageContextModel, all_fields=True)
class PageContext:
    pass


@strawberry.experimental.pydantic.type(PageRouteModel, all_fields=True)
class PageRoute:
    pass


@strawberry.experimental.pydantic.type(ItemDatasourceModel, all_fields=True)
class ItemDatasource:
    published_at: datetime


@strawberry.experimental.pydantic.type(ComponentModel, all_fields=True)
class Component:
    datasource_id: strawberry.Private[UUID | None]
    datasource: (
        Annotated["ItemDatasource", strawberry.lazy("app.features.publisher.graphql")] | None
    )
    params: JSON | None
    placeholders: list[
        Annotated["PagePlaceholder", strawberry.lazy("app.features.publisher.graphql")]
    ]


@strawberry.experimental.pydantic.type(PagePlaceholderModel, all_fields=True)
class PagePlaceholder:
    components: list[Annotated["Component", strawberry.lazy("app.features.publisher.graphql")]]


@strawberry.experimental.pydantic.type(PageModel, all_fields=True)
class Page:
    published_at: datetime


PageJSON = NewType("PageJSON", PageModel)

page_json_scalar = strawberry.scalar(
    name="PageJSON",
    description="Complete page document.",
    serialize=lambda value: jsonable_encoder(value, by_alias=True, sqlalchemy_safe=True),
    parse_value=lambda value: value,
)
