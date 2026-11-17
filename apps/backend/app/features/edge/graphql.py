from __future__ import annotations

from datetime import datetime
from typing import NewType
from uuid import UUID

import strawberry
from fastapi.encoders import jsonable_encoder
from strawberry.scalars import JSON

from .pydantic_models import (
    ItemDatasourceModel,
    ItemFieldModel,
    PageLanguageModel,
    PageLocaleModel,
    PageRouteModel,
    PageSiteModel,
    PageTemplateModel,
)


@strawberry.experimental.pydantic.type(ItemFieldModel, all_fields=True)
class ItemField:
    value: JSON | None


@strawberry.experimental.pydantic.type(PageTemplateModel, all_fields=True)
class PageTemplate:
    pass


@strawberry.experimental.pydantic.type(PageRouteModel, all_fields=True)
class PageRoute:
    pass


@strawberry.experimental.pydantic.type(ItemDatasourceModel, all_fields=True)
class ItemDatasource:
    published_at: datetime


@strawberry.experimental.pydantic.type(PageLanguageModel, all_fields=True)
class PageLanguage:
    pass


@strawberry.experimental.pydantic.type(PageLocaleModel, all_fields=True)
class PageLocale:
    pass


@strawberry.experimental.pydantic.type(PageSiteModel, all_fields=True)
class PageSite:
    pass


@strawberry.type
class PageContext:
    id: UUID
    name: str
    displayName: str
    description: str | None

    template: PageTemplate

    layoutName: str

    fields: list[ItemField]

    site: PageSite


@strawberry.type
class Component:
    id: UUID
    name: str
    datasource: ItemDatasource | None
    params: JSON | None
    order: int
    placeholders: list[PagePlaceholder]


@strawberry.type
class PagePlaceholder:
    key: str
    components: list[Component]


@strawberry.type
class Page:
    context: PageContext
    route: PageRoute
    placeholders: list[PagePlaceholder]
    publishedAt: datetime


PageJSON = NewType("PageJSON", Page)

page_json_scalar = strawberry.scalar(
    name="PageJSON",
    description="Complete page document.",
    serialize=lambda value: jsonable_encoder(value, by_alias=True, sqlalchemy_safe=True),
    parse_value=lambda value: value,
)
