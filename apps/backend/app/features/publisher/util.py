from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterator
from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy.orm import joinedload
from strawberry.scalars import JSON

from app.core.exceptions import ValidationError
from app.features.edge.graphql import (
    Component,
    ItemDatasource,
    ItemField,
    Page,
    PageContext,
    PagePlaceholder,
    PageRoute,
    PageSite,
    PageTemplate,
)
from app.features.edge.pydantic_models import (
    ComponentModel,
    ItemFieldModel,
    PageContextModel,
    PageLanguageModel,
    PageLocaleModel,
    PageModel,
    PagePlaceholderModel,
    PageRouteModel,
    PageSiteModel,
    PageTemplateModel,
)
from app.features.placement.models import Placement
from app.features.rendering.models import Rendering

if TYPE_CHECKING:
    from app.features.items.models import Item
    from app.features.items.util import ItemUtil
    from app.features.layout.models import Layout
    from app.features.media.repository import MediaRepository
    from app.features.nodes.util import NodeUtil
    from app.features.placeholder.models import Placeholder


def item_datasource_to_graphql(
    item_id: UUID,
    name: str,
    fields: list[ItemFieldModel] | None,
    published_at: datetime | None,
) -> ItemDatasource:
    return ItemDatasource(
        id=item_id,
        name=name,
        fields=[ItemField.from_pydantic(field) for field in fields or []],
        published_at=published_at,
    )


def iter_page_components(placeholders: list[PagePlaceholderModel]) -> Iterator[ComponentModel]:
    for placeholder in placeholders:
        for component in placeholder.components:
            yield component
            yield from iter_page_components(component.placeholders)


def _component_graphql_type(
    component: ComponentModel,
    datasources_by_id: dict[UUID, ItemDatasource],
) -> Component:
    datasource = (
        datasources_by_id.get(component.datasource_id)
        if component.datasource_id is not None
        else None
    )
    return Component(
        id=component.id,
        name=component.component_name,
        datasource=datasource,
        params=component.params,
        order=component.sort_order,
        placeholders=[
            _placeholder_graphql_type(placeholder, datasources_by_id)
            for placeholder in component.placeholders
        ],
    )


def _placeholder_graphql_type(
    placeholder: PagePlaceholderModel,
    datasources_by_id: dict[UUID, ItemDatasource],
) -> PagePlaceholder:
    return PagePlaceholder(
        key=placeholder.key,
        components=[
            _component_graphql_type(component, datasources_by_id)
            for component in placeholder.components
        ],
    )


def generate_page_data(
    page_model: PageModel,
    datasources_by_id: dict[UUID, ItemDatasource],
    published_at: datetime | None,
) -> Page:
    current_page_item = datasources_by_id.get(page_model.context.id)

    return Page(
        route=PageRoute.from_pydantic(page_model.route),
        context=PageContext(
            id=page_model.context.id,
            name=page_model.context.name,
            displayName=page_model.context.display_name,
            description=page_model.context.description,
            template=PageTemplate.from_pydantic(page_model.context.template),
            layoutName=page_model.context.layout_name,
            fields=current_page_item.fields if current_page_item else [],
            site=PageSite.from_pydantic(page_model.context.site),
        ),
        publishedAt=published_at,
        placeholders=[
            _placeholder_graphql_type(placeholder, datasources_by_id)
            for placeholder in page_model.placeholders
        ],
    )


async def build_item_fields(
    item: Item,
    item_util: "ItemUtil",
    media_repository: "MediaRepository",
) -> list[ItemFieldModel]:
    item_field_models: list[ItemFieldModel] = []
    groups = await item_util.get_effective_field_groups(item.id)

    for group in groups:
        for field in group.fields:
            value = field.value
            if (
                value is not None
                and field.template_field.field_type.name.lower() == "image"
                and isinstance(value, dict)
            ):
                image_value = dict(value)
                if image_value.get("media_id") is not None:
                    media = await media_repository.get_by_id(image_value["media_id"])
                    if media is None:
                        media = await media_repository.get_by_node_id(image_value["media_id"])
                    if media is not None:
                        image_value["image_url"] = media.secure_url
                        image_value["asset_id"] = media.asset_id
                        image_value["public_id"] = media.public_id
                        image_value["version"] = media.version
                        image_value["width"] = media.width
                        image_value["height"] = media.height
                        value = JSON(image_value)

            item_field_models.append(
                ItemFieldModel(
                    group_name=group.node.name,
                    id=field.id,
                    name=field.template_field.node.name,
                    field_type_name=field.template_field.field_type.name,
                    field_type_storage=field.template_field.field_type.storage_type,
                    value=value,
                )
            )

    return item_field_models


async def _get_placements_by_key(
    item_id: UUID,
    item_util: "ItemUtil",
) -> dict[str, list[Placement]]:
    placements = await item_util.placement_repository.get_by_item_id(
        item_id,
        joinedload(Placement.datasource),
        joinedload(Placement.rendering).joinedload(Rendering.placeholders),
    )

    placements_by_key: dict[str, list[Placement]] = defaultdict(list)
    for placement in placements:
        placements_by_key[placement.placeholder_key].append(placement)

    return placements_by_key


async def _build_components(
    placements: list[Placement],
    placements_by_key: dict[str, list[Placement]],
    datasource_ids: set[UUID],
) -> list[ComponentModel]:
    from app.features.placement.util import PlacementUtil

    components: list[ComponentModel] = []
    for placement in placements:
        if placement.datasource_id:
            datasource_ids.add(placement.datasource_id)

        component = ComponentModel(
            id=placement.id,
            component_name=placement.rendering.component_name,
            datasource_id=placement.datasource_id,
            params=placement.params,
            sort_order=placement.sort_order,
            placeholders=[],
        )

        for child_placeholder in placement.rendering.placeholders:
            dynamic_key = PlacementUtil.build_dynamic_placeholder_key(
                child_placeholder.key,
                placement.id,
            )
            dynamic_placements = sorted(
                placements_by_key.get(dynamic_key, []),
                key=lambda current_placement: current_placement.sort_order,
            )
            components_for_placeholder = await _build_components(
                dynamic_placements,
                placements_by_key,
                datasource_ids,
            )
            component.placeholders.append(
                PagePlaceholderModel(key=dynamic_key, components=components_for_placeholder)
            )

        components.append(component)

    return components


async def _build_placeholders(
    item_id: UUID,
    placeholders: list["Placeholder"],
    item_util: "ItemUtil",
) -> tuple[list[PagePlaceholderModel], set[UUID]]:
    placements_by_key = await _get_placements_by_key(item_id, item_util)
    page_placeholders: list[PagePlaceholderModel] = []
    datasource_ids: set[UUID] = set()

    for placeholder in placeholders:
        components = await _build_components(
            placements_by_key.get(placeholder.key, []),
            placements_by_key,
            datasource_ids,
        )
        page_placeholders.append(PagePlaceholderModel(key=placeholder.key, components=components))

    return page_placeholders, datasource_ids


async def build_page_presentation(
    item: Item,
    layout: Layout,
    item_util: "ItemUtil",
    node_util: "NodeUtil",
) -> tuple[PageModel, set[UUID]]:
    placeholders, datasource_ids = await _build_placeholders(
        item.id,
        layout.placeholders,
        item_util,
    )
    site = await node_util.get_ancestor_site(item.node_id)
    if site is None:
        raise ValidationError(
            "The above Page is not part of a Site. Move it under a site before publishing"
        )

    page = PageModel(
        context=PageContextModel(
            id=item.id,
            name=item.node.name,
            display_name=item.node.display_name,
            description=item.node.description,
            layout_name=layout.node.name,
            template=PageTemplateModel(
                id=item.template_id,
                name=item.template.node.name,
                display_name=item.template.node.display_name,
                path=item.template.node.path,
            ),
            site=PageSiteModel(
                id=site.id,
                node_id=site.node_id,
                name=site.node.name,
                display_name=site.node.display_name,
                description=site.node.description,
                domain=site.domain,
                default_locale=PageLocaleModel(
                    name=site.default_locale.name,
                    code=site.default_locale.code,
                    language=PageLanguageModel(
                        code=site.default_locale.language.code,
                        name=site.default_locale.language.name,
                        native_name=site.default_locale.language.native_name,
                    ),
                ),
                root_node_id=site.root_node_id,
                root_node_name=site.root_node.name if site.root_node else None,
                root_node_display_name=(site.root_node.display_name if site.root_node else None),
                root_node_path=site.root_node.path if site.root_node else None,
            ),
        ),
        route=PageRouteModel(path=item.node.path),
        placeholders=placeholders,
    )

    return page, datasource_ids
