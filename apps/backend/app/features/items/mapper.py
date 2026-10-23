from uuid import UUID

from app.features.nodes.mapper import model_to_schema
from app.features.templates.mapper import template_field_to_schema
from app.features.templates.models import TemplateField

from .graphql import ItemFieldInput, ItemFieldType, ItemInput, ItemType
from .models import Item, ItemField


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


def item_to_schema(item: Item, has_children: bool) -> ItemType:
    """
    Convert an Item model to its GraphQL schema type.
    """

    return ItemType(
        id=item.id,
        node_id=item.node_id,
        node=model_to_schema(item.node, has_children),
        template_id=item.template_id,
        created_at=item.created_at,
        updated_at=item.updated_at,
        published_at=item.published_at,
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
        template_id=item_input.template_id,
    )


def effective_item_field_to_schema(
    template_field: TemplateField, item_id: UUID, item_field: ItemField | None
) -> ItemFieldType:
    return ItemFieldType(
        id=item_field.id if item_field else None,
        template_field_id=item_field.template_field_id if item_field else template_field.id,
        template_field=template_field_to_schema(template_field),
        item_id=item_id,
        created_at=item_field.created_at if item_field else None,
        updated_at=item_field.updated_at if item_field else None,
        value=item_field.value if item_field else template_field.default_value,
    )
