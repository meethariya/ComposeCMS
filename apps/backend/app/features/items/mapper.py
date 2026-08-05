from .graphql import ItemFieldInput, ItemInput, ItemType, ItemFieldType
from .models import Item, ItemField

from app.features.templates.mapper import template_field_to_schema


def item_field_to_schema(item_field_model: ItemField) -> ItemFieldType:
	"""
		Convert an ItemField model to its GraphQL schema type.
	"""

	return ItemFieldType(
		id=item_field_model.id,
		item_id=item_field_model.item_id,
		template_field_id=item_field_model.template_field_id,
		value=item_field_model.value,
		template_field=template_field_to_schema(item_field_model.template_field),
		created_at=item_field_model.created_at,
		updated_at=item_field_model.updated_at,
	)


def item_to_schema(item_model: Item) -> ItemType:
	"""
		Convert an Item model to its GraphQL schema type.
	"""

	return ItemType(
		id=item_model.id,
		name=item_model.name,
		display_name=item_model.display_name,
		description=item_model.description,
		path=item_model.path,
		sort_order=item_model.sort_order,
		template_id=item_model.template_id,
		parent_id=item_model.parent_id,
		created_at=item_model.created_at,
		updated_at=item_model.updated_at,
	)

def item_field_input_to_model(item_field_input: ItemFieldInput) -> ItemField:
    """
        Convert an ItemFieldInput GraphQL input type to its model representation.
    """

    return ItemField(
        item_id=item_field_input.item_id,
        template_field_id=item_field_input.template_field_id,
        value=item_field_input.value,
    )

def item_input_to_model(item_input: ItemInput) -> Item:
	"""
        Convert an ItemInput GraphQL input type to its model representation
    """
	return Item(
		name=str(item_input.name),
		display_name=item_input.display_name if item_input.display_name is not None else item_input.name,
		description=item_input.description,
		sort_order=item_input.sort_order,
		template_id=item_input.template_id,
		parent_id=item_input.parent_id
    )
