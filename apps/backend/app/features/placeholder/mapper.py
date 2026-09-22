from app.features.nodes.mapper import model_to_schema

from .models import Placeholder
from .graphql import PlaceholderType

def placeholder_model_to_type(placeholder: Placeholder) -> PlaceholderType:
    return PlaceholderType(
        id=placeholder.id,
        node_id=placeholder.node_id,
        node=model_to_schema(placeholder.node),
        key=placeholder.key,
        updated_at=placeholder.updated_at,
        created_at=placeholder.created_at
    )
