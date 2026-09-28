import strawberry

from app.features.field_types import FieldTypeQuery, FieldTypeMutation

from app.features.templates import TemplateQuery, TemplateMutation, TemplateFieldQuery, TemplateFieldMutation

from app.features.items import ItemQuery, ItemMutation, ItemFieldQuery, ItemFieldMutation

from app.features.nodes import NodeQuery, NodeMutation

from app.features.media import MediaQuery, MediaMutation

from app.features.rendering.resolvers import RenderingQuery, RenderingMutation

from app.features.placeholder.resolvers import PlaceholderQuery, PlaceholderMutation

from app.features.layout.resolvers import LayoutQuery, LayoutMutation

from app.features.placement.resolvers import PlacementQuery, PlacementMutation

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
    PlacementQuery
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
    PlacementMutation
):
    pass


schema = strawberry.Schema(query=Query, mutation=Mutation)
