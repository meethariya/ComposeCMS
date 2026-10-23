from typing import TYPE_CHECKING, Any, override
from uuid import UUID

from sqlalchemy.orm import joinedload, selectinload
from strawberry import UNSET

from app.core import validate_field_value
from app.core.CopyableService import CopyableService, CopyContext
from app.core.exceptions import NotFoundError, ValidationError
from app.core.field_types.base import NodeType, ValidationConfig
from app.features.layout.mapper import layout_model_to_type
from app.features.nodes.mapper import create_input_to_model
from app.features.templates.repository import TemplateFieldRepository

from .graphql import (
    ItemFieldGroup,
    ItemFieldInput,
    ItemFieldType,
    ItemInput,
    ItemType,
    PublishItemInput,
    UpdateItemInput,
)
from .mapper import (
    item_field_input_to_model,
    item_field_to_schema,
    item_input_to_model,
    item_to_schema,
)
from .models import Item, ItemField
from .repository import ItemFieldRepository, ItemRepository

if TYPE_CHECKING:
    from app.features.layout.graphql import LayoutType
    from app.features.nodes import NodeUtil
    from app.features.publisher.service import PublishedPageService
    from app.features.templates import TemplateField
    from app.features.templates.util import TemplateUtil

    from .util import ItemUtil


async def _validated_value(template_field: TemplateField, field_value: Any):
    config = ValidationConfig(
        required=template_field.is_required,
        min_length=template_field.min_length,
        max_length=template_field.max_length,
        min_value=template_field.min_value,
        max_value=template_field.max_value,
        regex=template_field.regex,
    )

    field_value = validate_field_value(
        template_field.field_type.name, field_value, template_field.field_type.storage_type, config
    )
    return field_value


class ItemService(CopyableService):
    node_types = frozenset({NodeType.ITEM})

    def __init__(
        self,
        item_repository: ItemRepository,
        item_field_repository: ItemFieldRepository,
        template_util: TemplateUtil,
        item_util: ItemUtil,
        node_util: NodeUtil,
    ):
        self.item_repository = item_repository
        self.item_field_repository = item_field_repository
        self.node_util = node_util
        self.template_util = template_util
        self.item_util = item_util

    async def _get_by_node_id_helper(self, node_id: UUID) -> tuple[Item, bool] | None:
        """Gets an item by node id."""
        node_model = await self.node_util.get_by_id(node_id)
        if not node_model:
            raise NotFoundError("Node not found", field="Node")
        node, has_children = node_model

        item = await self.item_repository.get_by_node_id(node.id)
        if not item:
            raise NotFoundError("Item not found", field="Item")

        return (item, has_children)

    async def _copy_item_fields(self, original_item_id: UUID, new_item_id: UUID) -> None:
        item_fields = await self.item_field_repository.get_by_item_id(original_item_id)

        if len(item_fields) == 0:
            return

        new_item_fields = []
        for item_field in item_fields:
            new_item_field = self.node_util.clone_model_instance(
                item_field, set(["id", "created_at", "updated_at", "item_id"])
            )
            new_item_field.item_id = new_item_id
            new_item_fields.append(new_item_field)

        await self.item_field_repository.create_all(new_item_fields)

    async def create(self, item: ItemInput) -> ItemType:
        """Creates an item."""

        # create the node
        node_model = create_input_to_model(item.node)
        node_model.node_type = NodeType.ITEM
        node = await self.node_util.create_node(node_model)

        item_model = item_input_to_model(item)
        item_model.node = node

        template = await self.template_util.template_repository.get_by_id(item.template_id)
        if not template:
            template = await self.template_util.get_template_by_node_id(item.template_id)
            if not template:
                raise NotFoundError("Template field not found", field="Template Field")
            template = template[0]
            item_model.template_id = template.id
        item_model.template = template

        # create item
        item_model = await self.item_repository.create(item_model)

        await self.item_repository.db.commit()
        return item_to_schema(item_model, False)

    async def get_by_id(self, id: UUID) -> ItemType | None:
        """Gets an item by id"""
        item = await self.item_repository.get_by_id(id)
        if item is None:
            return None
        return item_to_schema(item, False)

    async def get_by_node_id(self, node_id: UUID) -> ItemType | None:
        """Gets an item by node id."""
        item_model = await self._get_by_node_id_helper(node_id)

        if not item_model:
            return None

        item, has_children = item_model

        return item_to_schema(item, has_children)

    async def get_by_path(self, path: str) -> ItemType | None:
        """Gets an item by path."""
        node_model = await self.node_util.get_by_path(path)
        if not node_model:
            return None
        node, has_children = node_model

        item = await self.item_repository.get_by_node_id(node.id)
        if not item:
            return None

        return item_to_schema(item, has_children)

    async def get_by_template_id(self, template_id: UUID) -> list["ItemType"]:
        """Get all items of a template."""
        return [
            item_to_schema(item, False)
            for item in await self.item_repository.get_by_template_id(template_id)
        ]

    async def delete(self, item_id: UUID) -> bool:
        """Deletes an node, item and its fields."""
        item_model = await self.item_repository.get_by_id(item_id)

        if not item_model:
            return False

        await self.node_util.delete(item_model.node)

        await self.item_repository.db.commit()
        return True

    async def update(self, item_node_id: UUID, update_item: UpdateItemInput) -> ItemType | None:
        """Update item's properties along with the fields supplied to it."""
        item = await self.item_repository.get_by_node_id(
            item_node_id, selectinload(Item.fields).selectinload(ItemField.template_field)
        )
        if not item:
            raise NotFoundError("Item not found", field="Item")

        item_fields_lookup = {field.template_field_id: field for field in item.fields}

        has_children: bool | None = None

        if update_item.node:
            node, has_children = await self.node_util.update_node(item.node, update_item.node)
            item.node = node

        if update_item.fields:
            for field in update_item.fields:
                if field.value is UNSET:
                    continue

                item_field = item_fields_lookup.get(field.template_field_id)
                if item_field:
                    # update item field
                    validated_value = await _validated_value(item_field.template_field, field.value)
                    if item_field.value != validated_value:
                        item_field.value = validated_value
                        await self.item_field_repository.update(item_field)
                else:
                    # create item field
                    template_field = await self.template_util.get_template_field_by_id(
                        field.template_field_id
                    )
                    if not template_field:
                        raise NotFoundError("Template field not found", field="Template field")

                    validated_value = await _validated_value(template_field, field.value)
                    item_field = item_field_input_to_model(
                        ItemFieldInput(
                            template_field_id=template_field.id,
                            item_id=item.id,
                            value=validated_value,
                        )
                    )
                    await self.item_field_repository.create(item_field)

        if has_children is None:
            has_children = await self.node_util.has_children(item.node_id)

        await self.item_repository.db.commit()
        return item_to_schema(item, has_children)

    async def get_effective_field_groups(self, item_id: UUID) -> list[ItemFieldGroup]:
        return await self.item_util.get_effective_field_groups(item_id)

    @override
    async def copy(self, context: CopyContext) -> None:
        """Copy an item and it's fields"""
        item_model = await self._get_by_node_id_helper(context.original_node_id)

        if not item_model:
            raise NotFoundError("Item not found", field="Item")

        item = item_model[0]

        # create new Item object
        new_item = self.node_util.clone_model_instance(
            item, set(["id", "created_at", "updated_at", "node_id"])
        )

        # update new node details
        new_item.node_id = context.new_node.id

        # save in DB to get UUID.
        new_item = await self.item_repository.create(new_item)

        # copy all the item fields
        await self._copy_item_fields(item.id, new_item.id)

    async def get_effective_layout(self, template_id: UUID) -> LayoutType | None:
        layout = await self.item_util.get_effective_layout(template_id)
        if layout is None:
            return None
        return layout_model_to_type(layout)

    async def publish(
        self, input: "PublishItemInput", publish_page_service: "PublishedPageService"
    ) -> bool:
        item: Item | None = None
        if input.node_id is not None and input.node_id is not UNSET:
            item = await self.item_repository.get_by_node_id(
                input.node_id, joinedload(Item.template)
            )
        elif input.item_id is not None and input.item_id is not UNSET:
            item = await self.item_repository.get_by_id(input.item_id, joinedload(Item.template))
        elif input.path is not None and input.path is not UNSET:
            node_model = await self.node_util.get_by_path(input.path)
            if not node_model:
                return False

            item = await self.item_repository.get_by_node_id(
                node_model[0].id, joinedload(Item.template)
            )
        else:
            raise ValidationError(
                "Provide either Node ID or Item ID or path of the item to be published"
            )
        if item is None:
            return False

        status = await self.item_util.publish(
            item, publish_page_service, input.include_datasources, input.include_children
        )

        if status:
            await self.item_repository.db.commit()
            await publish_page_service.published_page_repo.db.commit()
            await publish_page_service.published_item_repo.db.commit()
        else:
            await self.item_repository.db.rollback()
            await publish_page_service.published_page_repo.db.rollback()
            await publish_page_service.published_item_repo.db.rollback()

        return status


class ItemFieldService:
    def __init__(
        self,
        item_field_repository: ItemFieldRepository,
        template_field_repository: TemplateFieldRepository,
    ):
        self.item_field_repository = item_field_repository
        self.template_field_repository = template_field_repository

    async def create(self, input: ItemFieldInput) -> ItemFieldType:
        template_field = await self.template_field_repository.get_by_id(input.template_field_id)
        if not template_field:
            template_field = await self.template_field_repository.get_by_node_id(
                input.template_field_id
            )
            if not template_field:
                raise NotFoundError("Template field not found", field="Template field")

        item_field = item_field_input_to_model(
            ItemFieldInput(
                item_id=input.item_id,
                template_field_id=template_field.id,
                value=input.value,
            )
        )
        item_field.value = await _validated_value(template_field, item_field.value)

        item_field = await self.item_field_repository.create(item_field)
        await self.item_field_repository.db.commit()
        return item_field_to_schema(item_field)

    async def get(self, item_field_id: UUID) -> ItemFieldType | None:
        """Get item field by its ID"""
        item_field = await self.item_field_repository.get_by_id(item_field_id)
        if not item_field:
            return None
        return item_field_to_schema(item_field)

    async def get_by_item_id(self, item_id: UUID) -> list[ItemFieldType]:
        """Returns the fields associated with the given item ID."""
        item_field_models = await self.item_field_repository.get_by_item_id(item_id)
        return [item_field_to_schema(field) for field in item_field_models]

    async def update(self, item_field_id: UUID, item_field: ItemFieldInput) -> ItemFieldType | None:
        """Updates an item field"""
        item_field_model = await self.item_field_repository.get_by_id(item_field_id)

        if not item_field_model:
            return None

        item_field_model.value = await _validated_value(
            item_field_model.template_field, item_field.value
        )

        item_field_model = await self.item_field_repository.update(item_field_model)
        await self.item_field_repository.db.commit()
        return item_field_to_schema(item_field_model)
