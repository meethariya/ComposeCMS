import strawberry

from app.features.templates import TemplateQuery, TemplateMutation, TemplateFieldQuery, TemplateFieldMutation, FieldTypeQuery, FieldTypeMutation

from app.features.items import ItemQuery, ItemMutation, ItemFieldQuery, ItemFieldMutation

@strawberry.type
class Query(
    TemplateQuery,
    TemplateFieldQuery,
    FieldTypeQuery,
    ItemQuery,
    ItemFieldQuery
):
    pass


@strawberry.type
class Mutation(
    TemplateMutation,
    TemplateFieldMutation,
    FieldTypeMutation,
    ItemMutation,
    ItemFieldMutation
):
    pass


schema = strawberry.Schema(query=Query, mutation=Mutation)
