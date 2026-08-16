import strawberry

from app.features.templates import TemplateQuery, TemplateMutation, TemplateFieldQuery, TemplateFieldMutation, FieldTypeQuery, FieldTypeMutation

from app.features.items import ItemQuery, ItemMutation, ItemFieldQuery, ItemFieldMutation

from app.features.nodes import NodeQuery, NodeMutation

@strawberry.type
class Query(
    TemplateQuery,
    TemplateFieldQuery,
    FieldTypeQuery,
    ItemQuery,
    ItemFieldQuery,
    NodeQuery
):
    pass


@strawberry.type
class Mutation(
    TemplateMutation,
    TemplateFieldMutation,
    FieldTypeMutation,
    ItemMutation,
    ItemFieldMutation,
    NodeMutation
):
    pass


schema = strawberry.Schema(query=Query, mutation=Mutation)
