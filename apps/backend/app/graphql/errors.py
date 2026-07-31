from typing import Any
from graphql import GraphQLError


def format_error(error: GraphQLError) -> dict[str, Any]:
    return {
        "message": error.message,
        "path": error.path,
        "locations": error.locations,
        "extensions": error.extensions or {},
    }