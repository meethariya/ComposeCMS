from .graphql import PlacementType
from .models import Placement


def placement_model_to_type(placement: Placement) -> PlacementType:
    return PlacementType(
        id=placement.id,
        datasource_id=placement.datasource_id,
        rendering_id=placement.rendering_id,
        item_id=placement.item_id,
        placeholder_key=placement.placeholder_key,
        sort_order=placement.sort_order,
        params=placement.params,
        created_at=placement.created_at,
        updated_at=placement.updated_at,
    )
