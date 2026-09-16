from app.features.nodes.mapper import model_to_schema

from .models import Media
from .graphql import MediaType

def media_model_to_type(media:Media):
    return MediaType(
        id=media.id,
        node=model_to_schema(media.node),
        secure_url=media.secure_url,
        public_id=media.public_id,
        asset_id=media.asset_id,
        version=media.version,
        created_at=media.created_at,
        updated_at=media.updated_at,
    )
