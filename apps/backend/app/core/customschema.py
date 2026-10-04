from typing import Annotated

import strawberry
from graphql.language import StringValueNode, ValueNode

from app.core.exceptions import ValidationError

from .validators import MAX_NAME_LENGTH, NAME_REGEX_PATTERN, validate_node_name


def parse_literal(node: ValueNode, *args) -> str:
    if isinstance(node, StringValueNode):
        return validate_node_name(node.value)
    raise ValidationError("Invalid AST node type for ValidatedName")


ValidatedNameScalar = strawberry.scalar(
    str,
    name="ValidatedName",
    description=f"""
        A string that must satisfy the regex pattern
        '{NAME_REGEX_PATTERN}' and be at most {MAX_NAME_LENGTH} characters long.""",
    serialize=lambda v: str(v),
    parse_value=validate_node_name,
    parse_literal=parse_literal,
)
ValidatedName = Annotated[str, ValidatedNameScalar]
