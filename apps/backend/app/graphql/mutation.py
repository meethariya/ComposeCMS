import strawberry

@strawberry.type
class Mutation:
    @strawberry.field
    def hello(self) -> str:
        return "Welcome to ComposeCMS!, this is mutation"