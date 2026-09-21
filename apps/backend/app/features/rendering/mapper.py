from app.features.nodes.mapper import model_to_schema

from .models import Rendering
from .graphql import RenderingType


def rendering_model_to_type(model: Rendering) -> RenderingType:
    return RenderingType(
        id = model.id,
        node_id= model.node_id,
        node = model_to_schema(model.node),
        component_name= model.component_name,
        datasource_template_id= model.datasource_template_id,
        parameters_template_id= model.parameters_template_id,
        created_at= model.created_at,
        updated_at=model.updated_at
    )
