from __future__ import annotations

from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict
from pydantic.alias_generators import to_camel

from app.core.field_types.base import StorageType


class PageBaseModel(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
    )


class ItemFieldModel(BaseModel):
    id: UUID | None
    name: str
    group_name: str
    value: Any | None

    field_type_name: str
    field_type_storage: StorageType


class PageTemplateModel(BaseModel):
    id: UUID
    name: str
    display_name: str
    path: str


class PageLanguageModel(BaseModel):
    name: str
    native_name: str | None
    code: str


class PageLocaleModel(BaseModel):
    language: PageLanguageModel
    code: str
    name: str


class PageSiteModel(BaseModel):
    id: UUID

    node_id: UUID
    name: str
    display_name: str
    description: str | None
    domain: str | None = None

    default_locale: PageLocaleModel

    root_node_id: UUID | None = None
    root_node_name: str | None = None
    root_node_display_name: str | None = None
    root_node_path: str | None = None


class PageContextModel(BaseModel):
    id: UUID
    name: str
    display_name: str
    description: str | None

    template: PageTemplateModel

    layout_name: str

    site: PageSiteModel


class PageRouteModel(BaseModel):
    path: str


class ItemDatasourceModel(BaseModel):
    id: UUID
    name: str
    fields: list[ItemFieldModel]


class ComponentModel(BaseModel):
    id: UUID
    component_name: str
    datasource_id: UUID | None = None
    params: Any
    sort_order: int
    placeholders: list[PagePlaceholderModel]


class PagePlaceholderModel(BaseModel):
    key: str
    components: list[ComponentModel]


class PageModel(PageBaseModel):
    context: PageContextModel
    route: PageRouteModel
    placeholders: list[PagePlaceholderModel]
