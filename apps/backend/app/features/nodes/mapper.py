from strawberry import UNSET

from app.core.field_types.base import NodeType

from .graphql import NodeTypeType, CreateNodeInput
from .models import Node

def model_to_schema(model: Node, has_children: bool = False) -> NodeTypeType:
    """
        Convert an Node model to its GraphQL schema type.
    """
    return NodeTypeType(
        id= model.id,
        name=model.name,
        display_name=model.display_name,
        description=model.description,
        sort_order=model.sort_order,
        path=model.path,
        created_at=model.created_at,
        has_children=has_children,
        node_type=model.node_type,
        parent_id=model.parent_id,
        updated_at=model.updated_at,
    )

def create_input_to_model(input_node: CreateNodeInput) -> Node:
    return Node(
        name = input_node.name,
        display_name = input_node.display_name if input_node.display_name else input_node.name,
        description = input_node.description if input_node.description is not UNSET else None,
        sort_order = input_node.sort_order if input_node.sort_order is not UNSET else None,
        node_type = input_node.node_type if input_node.node_type else NodeType.FOLDER,
        parent_id = input_node.parent_id if input_node.parent_id is not UNSET else None,
    )
