import strawberry

from app.features.field_types import FieldTypeQuery, FieldTypeMutation

from app.features.templates import TemplateQuery, TemplateMutation, TemplateFieldQuery, TemplateFieldMutation

from app.features.items import ItemQuery, ItemMutation, ItemFieldQuery, ItemFieldMutation

from app.features.nodes import NodeQuery, NodeMutation

from app.features.media import MediaQuery, MediaMutation

@strawberry.type
class Query(
    TemplateQuery,
    TemplateFieldQuery,
    FieldTypeQuery,
    ItemQuery,
    ItemFieldQuery,
    NodeQuery,
    MediaQuery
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
    MediaMutation
):
    pass


schema = strawberry.Schema(query=Query, mutation=Mutation)
