import strawberry

from app.features.field_types import FieldTypeMutation, FieldTypeQuery
from app.features.items import ItemFieldMutation, ItemFieldQuery, ItemMutation, ItemQuery
from app.features.layout.resolvers import LayoutMutation, LayoutQuery
from app.features.media import MediaMutation, MediaQuery
from app.features.nodes import NodeMutation, NodeQuery
from app.features.placeholder.resolvers import PlaceholderMutation, PlaceholderQuery
from app.features.placement.resolvers import PlacementMutation, PlacementQuery
from app.features.rendering.resolvers import RenderingMutation, RenderingQuery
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
):
    pass


schema = strawberry.Schema(query=Query, mutation=Mutation)
