import strawberry
from strawberry.types import Info

from .context import Context

@strawberry.type
class Query:
    @strawberry.field
    def hello(self, info: Info[Context]) -> str:
        return f"Welcome to {info.context.app_name}!"