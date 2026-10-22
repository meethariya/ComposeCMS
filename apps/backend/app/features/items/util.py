from collections import defaultdict
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy.orm import selectinload

from app.core.exceptions import ConflictError, NotFoundError
from app.features.items.graphql import ItemFieldGroup, ItemFieldType
from app.features.nodes.mapper import model_to_schema

from .mapper import effective_item_field_to_schema
from .models import Item, ItemField

if TYPE_CHECKING:
    from app.features.layout.models import Layout
    from app.features.publisher.service import PublishedPageService
    from app.features.templates.util import TemplateUtil

    from .repository import ItemFieldRepository, ItemRepository


class ItemUtil:
    def __init__(
        self,
        item_repository: ItemRepository,
        item_field_repository: ItemFieldRepository,
        template_util: TemplateUtil,
    ) -> None:
        self.item_repository = item_repository
        self.item_field_repository = item_field_repository
        self.template_util = template_util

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

    async def publish_item(self, item: Item, publish_page_service: "PublishedPageService") -> bool:
        return False
