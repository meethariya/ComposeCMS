from uuid import UUID
from typing import Any, TYPE_CHECKING, override

from sqlalchemy.orm import selectinload
from strawberry import UNSET

from app.core import validate_field_value
from app.core.field_types.base import ValidationConfig
from app.core.CopyableService import CopyableService, CopyContext
from app.features.nodes.mapper import create_input_to_model

from .models import ItemField, Item
from .repository import ItemRepository, ItemFieldRepository
from .graphql import ItemFieldInput, ItemType, ItemFieldType, ItemInput, UpdateItemInput
from .mapper import item_to_schema, item_field_to_schema, item_input_to_model

if TYPE_CHECKING:
    from app.features.nodes import NodeUtil
    from app.features.templates.util import TemplateUtil
    from app.features.templates import TemplateField, TemplateRepository

async def _validated_value(template_field: "TemplateField", field_value: Any):
    config = ValidationConfig(
        required=template_field.is_required,
        min_length=template_field.min_length,
        max_length=template_field.max_length,
        min_value=template_field.min_value,
        max_value=template_field.max_value,
        regex=template_field.regex
    )

    field_value = validate_field_value(
        template_field.field_type.name,
        field_value,
        template_field.field_type.storage_type,
        config
    )
    return field_value

class ItemService(CopyableService):
    def __init__(
            self,
            item_repository: ItemRepository,
            item_field_repository: ItemFieldRepository,
            template_repository: "TemplateRepository",
            template_util: "TemplateUtil",
            node_util: "NodeUtil"):
        self.item_repository = item_repository
        self.item_field_repository = item_field_repository
        self.template_repository = template_repository
        self.node_util = node_util
        self.template_util = template_util

    async def _create_all_item_fields(self, item: Item) -> list[ItemField]:
        """Gets all the fields applicable for the item, set it's default values"""
        all_template_fields = await self.template_util.get_effective_fields(item.template_id)
        return [ItemField(
            template_field_id=template_field.id,
            value = template_field.default_value
        ) for template_field in all_template_fields]

    async def _get_by_node_id_helper(self, node_id: UUID) -> tuple[Item, bool] | None:
        """Gets an item by node id."""
        node_model = await self.node_util.get_by_id(node_id)
        if not node_model:
            raise ValueError("Node not found")
        node, has_children = node_model

        item = await self.item_repository.get_by_node_id(node.id)
        if not item:
            raise ValueError("Item not found")

        return (item, has_children)

    async def _copy_item_fields(self, original_item_id: UUID, new_item_id: UUID) -> None:
        item_fields = await self.item_field_repository.get_by_item_id(original_item_id)

        if len(item_fields) == 0:
            return

        new_item_fields = []
        for item_field in item_fields:
            new_item_field = self.node_util.clone_model_instance(item_field, set([
                "id",
                "created_at",
                "updated_at",
                "item_id"
            ]))
            new_item_field.item_id = new_item_id
            new_item_fields.append(new_item_field)

        await self.item_field_repository.create_all(new_item_fields)

    async def create(self, item: ItemInput) -> ItemType:
        """Creates an item its fields and also sets default value if present."""

        # create the node
        node_model = create_input_to_model(item.node)
        node = await self.node_util.create_node(node_model)

        item_model = item_input_to_model(item)
        item_model.node = node

        # get all the fields applicable to the item
        item_model.fields = await self._create_all_item_fields(item_model)

        # create item
        item_model = await self.item_repository.create(item_model)

        await self.item_repository.db.commit()
        return item_to_schema(item_model, False)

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
            raise ValueError("Node not found")
        node, has_children = node_model

        item = await self.item_repository.get_by_node_id(node.id)
        if not item:
            raise ValueError("Item not found")

        return item_to_schema(item, has_children)

    async def delete(self, item_id: UUID) -> bool:
        """Deletes an node, item and its fields."""
        item_model = await self.item_repository.get_by_id(item_id)

        if not item_model:
            return False

        await self.node_util.delete(item_model.node)

        await self.item_repository.db.commit()
        return True

    async def update(self, item_id: UUID, update_item: UpdateItemInput) -> ItemType | None:
        """Update item's properties along with the fields supplied to it."""
        item = await self.item_repository.get_by_id(item_id, selectinload(Item.fields))
        if not item:
            raise ValueError("Item not found.")

        has_children:bool | None = None

        if update_item.node:
            node, has_children = await self.node_util.update_node(item.node, update_item.node)
            item.node = node

        await self.item_repository.update(item)

        if update_item.fields:
            for field in update_item.fields:
                if field.value is UNSET:
                    continue

                item_field_model = await self.item_field_repository.get_by_id(field.id)
                if not item_field_model:
                    raise ValueError(f"Item field {field.id} not found.")

                validated_value = await _validated_value(item_field_model.template_field, field.value)
                if item_field_model.value != validated_value:
                    item_field_model.value = validated_value
                    await self.item_field_repository.update(item_field_model)

        if has_children is None:
            has_children = await self.node_util.has_children(item.node_id)

        await self.item_repository.db.commit()
        return item_to_schema(item, has_children)

    @override
    async def copy(self, context: CopyContext) -> None:
        """Copy an item and it's fields"""
        item_model = await self._get_by_node_id_helper(context.original_node_id)

        if not item_model:
            raise ValueError("Item not found")

        item = item_model[0]

        # create new Item object
        new_item = self.node_util.clone_model_instance(item, set([
            "id",
            "created_at",
            "updated_at",
            "node_id"
            ])
        )

        # update new node details
        new_item.node_id = context.new_node.id

        # save in DB to get UUID.
        new_item = await self.item_repository.create(new_item)

        # copy all the item fields
        await self._copy_item_fields(item.id, new_item.id)


class ItemFieldService:
    def __init__(self, item_field_repository: ItemFieldRepository):
        self.item_field_repository = item_field_repository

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

        item_field_model.value = await _validated_value(item_field_model.template_field, item_field.value)

        item_field_model = await self.item_field_repository.update(item_field_model)
        await self.item_field_repository.db.commit()
        return item_field_to_schema(item_field_model)
