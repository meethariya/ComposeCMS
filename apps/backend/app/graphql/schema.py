import strawberry
from strawberry.schema.config import StrawberryConfig

from app.features.edge.graphql import Page, PageJSON, page_json_scalar
from app.features.edge.resolvers import PublishedPageQuery
from app.features.field_types import FieldTypeMutation, FieldTypeQuery
from app.features.items import ItemFieldMutation, ItemFieldQuery, ItemMutation, ItemQuery
from app.features.language.resolvers import (
    LanguageMutation,
    LanguageQuery,
    LocaleMutation,
    LocaleQuery,
)
from app.features.layout.resolvers import LayoutMutation, LayoutQuery
from app.features.media import MediaMutation, MediaQuery
from app.features.nodes import NodeMutation, NodeQuery
from app.features.placeholder.resolvers import PlaceholderMutation, PlaceholderQuery
from app.features.placement.resolvers import PlacementMutation, PlacementQuery
from app.features.presentation.graphql import (
    Presentation,
    PresentationJSON,
    presentation_json_scalar,
)
from app.features.publisher.resolvers import PublishMutation, PublishQuery
from app.features.rendering.resolvers import RenderingMutation, RenderingQuery
from app.features.secrets.resolvers import SecretMutation, SecretQuery
from app.features.site.resolvers import SiteMutation, SiteQuery
from app.features.templates import (
    TemplateFieldMutation,
    TemplateFieldQuery,
    TemplateMutation,
    TemplateQuery,
)


@strawberry.type
class Query(
    TemplateQuery,
    TemplateFieldQuery,
    FieldTypeQuery,
    ItemQuery,
    ItemFieldQuery,
    NodeQuery,
    MediaQuery,
    RenderingQuery,
    PlaceholderQuery,
    LayoutQuery,
    PlacementQuery,
    PublishQuery,
    LanguageQuery,
    LocaleQuery,
    SiteQuery,
    SecretQuery,
):
    pass


@strawberry.type
class Mutation(
    TemplateMutation,
    TemplateFieldMutation,
    FieldTypeMutation,
    ItemMutation,
    ItemFieldMutation,
    NodeMutation,
    MediaMutation,
    RenderingMutation,
    PlaceholderMutation,
    LayoutMutation,
    PlacementMutation,
    PublishMutation,
    LanguageMutation,
    LocaleMutation,
    SiteMutation,
    SecretMutation,
):
    pass


@strawberry.type
class EdgeQuery(PublishedPageQuery):
    pass


schema = strawberry.Schema(
    query=Query,
    mutation=Mutation,
    types=[Presentation],
    config=StrawberryConfig(
        scalar_map={
            PresentationJSON: presentation_json_scalar,
            PageJSON: page_json_scalar,
        },
    ),
)

edge_schema = strawberry.Schema(
    query=EdgeQuery,
    types=[Page],
    config=StrawberryConfig(
        auto_camel_case=True,
        scalar_map={
            PageJSON: page_json_scalar,
        },
    ),
)
