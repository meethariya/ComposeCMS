from uuid import UUID
import posixpath
from typing import Any, Type, Set, TypeVar
from sqlalchemy import inspect
from sqlalchemy.orm import selectinload
from strawberry import UNSET

from app.features.templates import TemplateRepository
from app.core import validate_item_name, validate_field_value
from app.core.field_types.base import ValidationConfig
from app.features.templates import TemplateField

from .models import ItemField, Item
from .repository import ItemRepository, ItemFieldRepository
from .graphql import ItemFieldInput, ItemType, ItemFieldType, ItemInput, UpdateItemInput
from .mapper import item_to_schema, item_field_to_schema, item_input_to_model

T = TypeVar("T")

def _clone_model_instance(instance: T, exclude_fields: Set[str]) -> T:
    """Clones a flat SQLAlchemy 2.0 object, automatically skipping IDs,

    internal states, and any nested relationships.
    """
    model_class: Type[T] = instance.__class__
    mapper = inspect(model_class)

    if instance is None or mapper is None:
        raise ValueError("Invalid model")

    # 1. Dynamically find primary keys (ID) to ensure they are excluded
    pk_fields = {key.name for key in mapper.primary_key}
    full_exclude = pk_fields.union(exclude_fields)

    # 2. Extract column data while explicitly bypassing relationship fields
    clean_data: dict[str, Any] = {}
    for column in mapper.column_attrs:
        if column.key not in full_exclude:
            clean_data[column.key] = getattr(instance, column.key)

    # 3. Instantiate an entirely new, detached object
    return model_class(**clean_data)

async def _validated_value(template_field: TemplateField, field_value: Any):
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

class ItemService:
    def __init__(
            self,
            item_repository: ItemRepository,
            item_field_repository: ItemFieldRepository,
            template_repository: TemplateRepository):
        self.item_repository = item_repository
        self.item_field_repository = item_field_repository
        self.template_repository = template_repository

    async def _generate_item_path(self, item: Item) -> str:
        """Generates path for item using parent's path"""
        parent_path = "/"
        if item.parent_id:
            parent_item = await self.item_repository.get_by_id(item.parent_id)
            if not parent_item:
                raise ValueError("Parent item not found")
            else:
                parent_path = parent_item.path + "/"
        return posixpath.join(parent_path, item.name)

    async def _create_all_item_fields(self, item: Item) -> list[ItemField]:
        """Gets all the fields applicable for the item, set it's default values"""
        all_template_fields = await self.template_repository.get_all_inherited_fields(item.template_id)
        return [ItemField(
            template_field_id=template_field.id,
            value = template_field.default_value
        ) for template_field in all_template_fields]

    async def create(self, item: ItemInput) -> ItemType:
        """Creates an item its fields and also sets default value if present."""

        validate_item_name(item.name)
        item_model = item_input_to_model(item)

        # set item path
        item_model.path = await self._generate_item_path(item_model)

        # get all the fields applicable to the item
        item_model.fields = await self._create_all_item_fields(item_model)

        # create item
        item_model = await self.item_repository.create(item_model)

        await self.item_repository.db.commit()
        return item_to_schema(item_model)

    async def get_children(self, item_id: UUID) -> list[ItemType]:
        """Returns the children of the given item."""
        item_models = await self.item_repository.get_children(item_id)
        return [item_to_schema(item_model) for item_model in item_models]

    async def get_by_id(self, item_id: UUID) -> ItemType | None:
        """Returns the item with the given ID, or None if it doesn't exist."""
        item_model = await self.item_repository.get_by_id(item_id)
        return item_to_schema(item_model) if item_model else None

    async def get_by_path(self, path: str) -> ItemType | None:
        """Returns the item with the given path, or None if it doesn't exist"""
        item_model = await self.item_repository.get_by_path(path)
        return item_to_schema(item_model) if item_model else None

    async def update(self, item_id: UUID, item: ItemInput) -> ItemType | None:
        """Updates an item and its fields."""
        item_model = await self.item_repository.get_by_id(item_id)

        if not item_model:
            return None

        # update path if name has changed
        if item_model.name != item.name:
            await self._rename(item_model, item.name)

        if item.display_name is not None:
            item_model.display_name = item.display_name

        item_model.description = item.description

        if item.sort_order is not None:
            item_model.sort_order = item.sort_order

        item_model = await self.item_repository.update(item_model)
        await self.item_repository.db.commit()
        return item_to_schema(item_model)

    async def delete(self, item_id: UUID) -> bool:
        """Deletes an item and its fields."""
        item_model = await self.item_repository.get_by_id(item_id)

        if not item_model:
            return False

        await self.item_repository.delete(item_model)
        await self.item_repository.db.commit()
        return True

    async def _change_descendants_paths(self, old_path: str, new_path: str) -> None:
        """Change the path of all descendants"""
        descendants = await self.item_repository.get_descendants(old_path)

        for descendant in descendants:
            descendant.path = descendant.path.replace(old_path, new_path, 1)

    async def _rename(self, item: Item, name: str) -> Item:
        """Rename an item if it exists. Update its paths and paths of its decendants"""

        if item.name == name:
            return item

        validate_item_name(name)

        if await self.item_repository.has_sibling_with_name(item, name, None):
            raise ValueError("Duplicate name under same parent cannot be resolved")

        old_path = item.path
        head, _ = posixpath.split(old_path)
        new_path = posixpath.join(head, name)

        item.name = name
        item.path = new_path

        await self._change_descendants_paths(old_path, new_path)

        return item

    async def move(self, item_id: UUID, parent_id: UUID) -> ItemType:
        if item_id == parent_id:
            raise ValueError("Invalid move operation.")

        item = await self.item_repository.get_by_id(item_id, selectinload(Item.parent))
        parent = await self.item_repository.get_by_id(parent_id)

        if item is None:
            raise ValueError("Item not found.")
        if parent is None:
            raise ValueError("Parent not found.")

        if item.parent is None:
            raise ValueError("Cannot move root item.")

        if item.parent_id == parent.id:
            return item_to_schema(item)

        if await self.item_repository.has_sibling_with_name(item, item.name, parent.id):
            raise ValueError("Duplicate name under same parent cannot be resolved.")

        if parent.path.startswith(item.path + "/"):
            raise ValueError("Cannot move an item into its own descendant.")

        old_path = item.path
        new_path = posixpath.join(parent.path, item.name)

        item.parent_id = parent.id
        item.path = new_path

        await self._change_descendants_paths(old_path, new_path)

        await self.item_repository.db.commit()
        await self.item_repository.db.refresh(item)

        return item_to_schema(item)

    async def _determine_name(self, item_name: str, parent_id: UUID) -> str:
        """
        Iteratively checks for names. If name is unavailable, prefixes with `copy-of` to the existing name.
        If that's also unavailable then starts adding suffix from 1 to 20, before raising an Error.
        Example. item_name: author. Iteratively assigns `copy-of-author, copy-of-author-1, copy-of-author-2, ...
        copy-of-author-20`
        """
        if await self.item_repository.is_name_available(parent_id, item_name):
            return item_name

        i = 0
        while(True):
            if i>=20:
                raise ValueError("Please rename few items under the parent before copying.")
            new_name = f"copy-of-{item_name}"
            if i != 0:
                new_name += f"-{i}"
            if await self.item_repository.is_name_available(parent_id, new_name):
                return new_name
            i += 1

    async def _copy_item_fields(self, original_item_id: UUID, new_item_id: UUID) -> None:
        item_fields = await self.item_field_repository.get_by_item_id(original_item_id)

        if len(item_fields) == 0:
            return

        new_item_fields = []
        for item_field in item_fields:
            new_item_field = _clone_model_instance(item_field, set([
                "id",
                "created_at",
                "updated_at",
                "item_id"
            ]))
            new_item_field.item_id = new_item_id
            new_item_fields.append(new_item_field)

        await self.item_field_repository.create_all(new_item_fields)

    async def _recursive_item_copy(self, item: Item, parent: Item, is_root: bool = False) -> Item:
        """Recursively copies items and it's children using DFS approach. Also copies all the Item Fields."""

        # get name for new item
        new_item_name = await self._determine_name(item.name, parent.id) if is_root else item.name

        # determine new path
        new_path = posixpath.join(parent.path, new_item_name)

        # create new Item object
        new_item = _clone_model_instance(item, set([
            "id",
            "created_at",
            "updated_at",
            "name",
            "path",
            "parent_id"
            ])
        )

        # update props of new fields
        new_item.name = new_item_name
        new_item.path = new_path
        new_item.parent_id = parent.id

        # save in DB to get UUID.
        new_item = await self.item_repository.create(new_item)

        # copy all the item fields
        await self._copy_item_fields(item.id, new_item.id)

        # DFS
        children = await self.item_repository.get_children(item.id)
        for child in children:
            await self._recursive_item_copy(child, new_item)

        return new_item

    async def copy(self, item_id: UUID, parent_id: UUID) -> ItemType:
        """Copy an item and its subtree, under different item."""

        if item_id == parent_id:
            raise ValueError("Invalid copy action.")

        item = await self.item_repository.get_by_id(item_id, selectinload(Item.parent))
        parent = await self.item_repository.get_by_id(parent_id)

        if item is None:
            raise ValueError("Item not found.")

        if parent is None:
            raise ValueError("Parent not found.")

        if parent.path.startswith(item.path + "/"):
            raise ValueError("Cannot copy an item into its own descendant.")

        new_item = await self._recursive_item_copy(item, parent, True)
        await self.item_repository.db.commit()

        return item_to_schema(new_item)

    async def update_with_fields(self, item_id: UUID, update_item: UpdateItemInput) -> ItemType | None:
        """Update item's properties along with the fields supplied to it."""
        item = await self.item_repository.get_by_id(item_id, selectinload(Item.fields))
        if not item:
            raise ValueError("Item not found.")

        if update_item.name is not UNSET and update_item.name is not None and item.name != update_item.name:
            item = await self._rename(item, update_item.name)

        if update_item.display_name is not UNSET and update_item.display_name is not None and item.display_name != update_item.display_name:
            item.display_name = update_item.display_name

        if update_item.description is not UNSET:
            item.description = update_item.description

        if update_item.sort_order is not UNSET and update_item.sort_order is not None and item.sort_order != update_item.sort_order:
            item.sort_order = update_item.sort_order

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

        await self.item_repository.db.commit()
        return item_to_schema(item)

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
