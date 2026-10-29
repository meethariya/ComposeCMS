from collections import defaultdict
from datetime import UTC, datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy.orm import joinedload, selectinload

from app.core.exceptions import ConflictError, NotFoundError
from app.features.edge.models import PublishedItem, PublishedPage
from app.features.edge.pydantic_models import (
    ComponentModel,
    ItemFieldModel,
    PageContextModel,
    PageModel,
    PagePlaceholderModel,
    PageRouteModel,
    PageTemplateModel,
)
from app.features.items.graphql import ItemFieldGroup, ItemFieldType
from app.features.nodes.mapper import model_to_schema
from app.features.placement.models import Placement
from app.features.placement.util import PlacementUtil
from app.features.rendering.models import Rendering

from .mapper import effective_item_field_to_schema
from .models import Item, ItemField

if TYPE_CHECKING:
    from app.features.edge.service import PublishedPageService
    from app.features.layout.models import Layout
    from app.features.placeholder.models import Placeholder
    from app.features.placement.repository import PlacementRepository
    from app.features.templates.util import TemplateUtil

    from .repository import ItemFieldRepository, ItemRepository


class ItemUtil:
    def __init__(
        self,
        item_repository: ItemRepository,
        item_field_repository: ItemFieldRepository,
        template_util: TemplateUtil,
        placement_repository: "PlacementRepository",
    ) -> None:
        self.item_repository = item_repository
        self.item_field_repository = item_field_repository
        self.template_util = template_util
        self.placement_repository = placement_repository

    async def get_effective_field_groups(self, item_id: UUID) -> list[ItemFieldGroup]:
        item = await self.item_repository.get_by_id(item_id)

        if not item:
            raise NotFoundError(f"Item with ID {item_id} not found", field="Item")

        # get effective groups
        effective_groups = await self.template_util.get_effective_groups(item.template_id)
        effective_groups_lookup = {group.id: group for group in effective_groups}

        # get effective fields
        effective_fields = await self.template_util.get_effective_fields(item.template_id)

        item_fields = await self.item_field_repository.get_by_item_id(
            item.id, selectinload(ItemField.template_field)
        )
        item_fields_lookup = {
            item_field.template_field_id: item_field for item_field in item_fields
        }

        fields_by_group: dict[UUID, list[ItemFieldType]] = defaultdict(list)

        for template_field in effective_fields:
            group_id = template_field.node.parent_id

            if not group_id:
                # ignore since field may never be root item
                raise ConflictError(
                    f"Template Field {template_field.id} is not assigned to a group"
                )

            if group_id not in effective_groups_lookup:
                raise ConflictError(
                    f"""TemplateField {template_field.id} belongs
                    to unknown effective group {group_id}"""
                )

            item_field = item_fields_lookup.get(template_field.id)
            fields_by_group[group_id].append(
                effective_item_field_to_schema(template_field, item_id, item_field)
            )

        output: list[ItemFieldGroup] = []
        for group in effective_groups:
            group_fields = fields_by_group.get(group.id, [])
            output.append(
                ItemFieldGroup(
                    node=model_to_schema(group, len(group_fields) > 0), fields=group_fields
                )
            )

        return output

    async def get_effective_layout(self, template_id: UUID) -> Layout | None:
        return await self.template_util.get_effective_layout(template_id)

    async def _get_placements_by_key(self, item_id: UUID) -> dict[str, list[Placement]]:
        placements = await self.placement_repository.get_by_item_id(
            item_id,
            joinedload(Placement.datasource),
            joinedload(Placement.rendering).joinedload(Rendering.placeholders),
        )

        placements_by_key: dict[str, list[Placement]] = defaultdict(list)

        for placement in placements:
            placements_by_key[placement.placeholder_key].append(placement)

        return placements_by_key

    async def _build_components(
        self,
        placements: list[Placement],
        placements_by_key: "dict[str, list[Placement]]",
        ds_ids: set[UUID],
    ) -> list[ComponentModel]:

        components: list[ComponentModel] = []

        for placement in placements:
            if placement.datasource_id:
                ds_ids.add(placement.datasource_id)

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
                    child_placeholder.key, placement.id
                )

                dynamic_placements = sorted(
                    placements_by_key.get(dynamic_key, []), key=lambda p: p.sort_order
                )

                comps = await self._build_components(
                    dynamic_placements,
                    placements_by_key,
                    ds_ids,
                )
                component.placeholders.append(
                    PagePlaceholderModel(
                        key=dynamic_key,
                        components=comps,
                    )
                )

            components.append(component)

        return components

    async def _build_placeholders(
        self,
        item_id: UUID,
        placeholders: "list[Placeholder]",
    ) -> tuple[list[PagePlaceholderModel], set[UUID]]:
        placements_by_key = await self._get_placements_by_key(item_id)

        page_placeholders: list[PagePlaceholderModel] = []
        ds_ids = set()

        for placeholder in placeholders:
            placements = placements_by_key.get(placeholder.key, [])
            components = await self._build_components(
                placements,
                placements_by_key,
                ds_ids,
            )

            page_placeholders.append(
                PagePlaceholderModel(
                    key=placeholder.key,
                    components=components,
                )
            )

        return page_placeholders, ds_ids

    async def _build_page_presentation(
        self, item: "Item", layout: "Layout"
    ) -> tuple[PageModel, set[UUID]]:
        placeholders, datasource_ids = await self._build_placeholders(item.id, layout.placeholders)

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
            ),
            route=PageRouteModel(path=item.node.path),
            placeholders=placeholders,
        )

        return page, datasource_ids

    async def _publish_datasource(
        self, item: Item, publish_page_service: "PublishedPageService"
    ) -> None:

        data = PublishedItem(item_id=item.id, name=item.node.name, path=item.node.path)

        item_field_models = []
        groups = await self.get_effective_field_groups(item.id)
        for group in groups:
            for field in group.fields:
                item_field_models.append(
                    ItemFieldModel(
                        group_name=group.node.name,
                        id=field.id,
                        name=field.template_field.node.name,
                        field_type_name=field.template_field.field_type.name,
                        field_type_storage=field.template_field.field_type.storage_type,
                        value=field.value,
                    )
                )
        data.fields = item_field_models
        existing_data = await publish_page_service.published_item_repo.get_by_item_id(item.id)
        if existing_data is None:
            # create new datasource
            data = await publish_page_service.published_item_repo.create(data)
        else:
            # update existing datasource
            existing_data.path = data.path
            existing_data.item_id = data.item_id
            existing_data.fields = data.fields
            existing_data.name = data.name

            data = await publish_page_service.published_item_repo.update(existing_data)

    async def _publish_presentation(
        self,
        item: Item,
        publish_page_service: "PublishedPageService",
        effective_layout: "Layout",
        include_datasources: bool,
    ) -> None:
        existing_page = await publish_page_service.published_page_repo.get_by_item_id(item.id)
        page = PublishedPage(item_id=item.id, path=item.node.path)
        page.presentation, datasource_uuids = await self._build_page_presentation(
            item, effective_layout
        )
        if existing_page is None:
            # never been publshed before, create new record
            page = await publish_page_service.published_page_repo.create(page)
        else:
            # update the published page
            existing_page.item_id = page.item_id
            existing_page.path = page.path
            existing_page.presentation = page.presentation

            page = await publish_page_service.published_page_repo.update(existing_page)

        # publish current page's fields as well
        await self._publish_datasource(item, publish_page_service)

        if include_datasources:
            datasources = await self.item_repository.get_all_by_ids(
                list(datasource_uuids), joinedload(Item.template)
            )
            for datasource in datasources:
                if datasource is not None:
                    await self._publish_datasource(datasource, publish_page_service)

    async def publish(
        self,
        item: Item,
        publish_page_service: "PublishedPageService",
        include_datasources: bool,
        include_children: bool,
        publish_presentation: bool = True,
    ) -> bool:
        effective_layout = await self.template_util.get_effective_layout(item.template_id)
        if (not publish_presentation) or (effective_layout is None):
            # no presentation present, just publish as data
            await self._publish_datasource(item, publish_page_service)
        else:
            # publish the layout presentation as well
            await self._publish_presentation(
                item, publish_page_service, effective_layout, include_datasources
            )

        item.published_at = datetime.now(UTC)
        await self.item_repository.update(item)

        if include_children:
            children = await self.template_util.node_util.get_children(item.node_id)
            children_node_ids = list(map(lambda n: n[0].id, children))
            children = await self.item_repository.get_all_by_node_ids(children_node_ids)
            for child in children:
                if child is not None:
                    await self.publish(
                        child,
                        publish_page_service,
                        include_datasources,
                        include_children,
                        publish_presentation,
                    )

        return True
