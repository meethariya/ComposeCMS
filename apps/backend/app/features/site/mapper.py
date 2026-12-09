from app.features.language.mapper import locale_model_to_type
from app.features.nodes.mapper import model_to_schema

from .graphql import SiteType
from .models import Site


def site_model_to_type(site: Site) -> SiteType:
    return SiteType(
        id=site.id,
        node_id=site.node_id,
        node=model_to_schema(site.node),
        domain=site.domain,
        default_locale_id=site.default_locale_id,
        default_locale=locale_model_to_type(site.default_locale),
        root_node_id=site.root_node_id,
        root_node=model_to_schema(site.root_node) if site.root_node else None,
        created_at=site.created_at,
        updated_at=site.updated_at,
    )
