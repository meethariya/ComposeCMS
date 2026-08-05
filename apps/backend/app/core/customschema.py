import strawberry
from typing import Annotated
from graphql.language import StringValueNode, ValueNode

from .validators import validate_item_name, NAME_REGEX_PATTERN, MAX_NAME_LENGTH

def parse_literal(node: ValueNode, *args) -> str:
    if isinstance(node, StringValueNode):
        return validate_item_name(node.value)
    raise ValueError("Invalid AST node type for ValidatedName")

ValidatedNameScalar = strawberry.scalar(
    str,
    name="ValidatedName",
    description= f"A string that must satisfy the regex pattern '{NAME_REGEX_PATTERN}' and be at most {MAX_NAME_LENGTH} characters long.",
    serialize=lambda v: str(v),
    parse_value=validate_item_name,
    parse_literal=parse_literal
)
ValidatedName = Annotated[str, ValidatedNameScalar]
