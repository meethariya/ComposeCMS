import strawberry

from app.features.templates import TemplateQuery, TemplateMutation, TemplateFieldQuery, TemplateFieldMutation, FieldTypeQuery, FieldTypeMutation

@strawberry.type
class Query(
    TemplateQuery,
    TemplateFieldQuery,
    FieldTypeQuery
):
    pass


@strawberry.type
class Mutation(
    TemplateMutation,
    TemplateFieldMutation,
    FieldTypeMutation
):
    pass


schema = strawberry.Schema(query=Query, mutation=Mutation)
