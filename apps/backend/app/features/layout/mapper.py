from app.features.nodes.mapper import model_to_schema
from app.features.placeholder.mapper import placeholder_model_to_type

from .graphql import LayoutType
from .models import Layout


def layout_model_to_type(layout: Layout) -> LayoutType:
    return LayoutType(
        id=layout.id,
        node=model_to_schema(layout.node),
        node_id=layout.node_id,
        placeholders=[
            placeholder_model_to_type(placeholder) for placeholder in layout.placeholders
        ],
        created_at=layout.created_at,
        updated_at=layout.updated_at,
    )
