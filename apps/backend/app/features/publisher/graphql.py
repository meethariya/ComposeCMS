from __future__ import annotations

from datetime import datetime
from typing import NewType
from uuid import UUID

import strawberry
from fastapi.encoders import jsonable_encoder
from strawberry.scalars import JSON


@strawberry.type
class ItemDatasource:
    id: UUID | None
    name: str
    fields: JSON | None

    published_at: datetime


@strawberry.type
class PageTemplate:
    id: UUID
    name: str
    display_name: str
    path: str


@strawberry.type
class PageContext:
    id: UUID
    name: str
    display_name: str
    description: str | None

    template: PageTemplate

    fields: JSON | None

    layout: str

    published_at: datetime


@strawberry.type
class PageRoute:
    path: str


@strawberry.type
class Component:
    id: UUID
    component_name: str
    datasource: ItemDatasource | None
    params: JSON | None
    sort_order: int
    placeholders: list["LayoutPlaceholder"]


@strawberry.type(name="Placeholder")
class LayoutPlaceholder:
    key: str
    components: list["Component"]


@strawberry.type
class Page:
    context: PageContext
    route: PageRoute
    placeholders: list[LayoutPlaceholder]


PageJSON = NewType("PageJSON", Page)

page_json_scalar = strawberry.scalar(
    name="PageJSON",
    description="Complete page document.",
    serialize=lambda value: jsonable_encoder(value, by_alias=True, sqlalchemy_safe=True),
    parse_value=lambda value: value,
)
