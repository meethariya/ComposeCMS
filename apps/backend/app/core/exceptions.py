from graphql import GraphQLError


class ComposeCMSException(GraphQLError):
    def __init__(
        self,
        message: str,
        code: str = "INTERNAL_ERROR",
        **extensions,
    ):
        super().__init__(
            message=message,
            extensions={
                "code": code,
                **extensions,
            },
        )

class NotFoundError(ComposeCMSException):
    def __init__(self, message: str, **extensions):
        super().__init__(message, code="NOT_FOUND", extensions=extensions)


class ValidationError(ComposeCMSException):
    def __init__(self, message: str, **extensions):
        super().__init__(message, code="VALIDATION_ERROR", extensions=extensions)


class ConflictError(ComposeCMSException):
    def __init__(self, message: str, **extensions):
        super().__init__(message, code="CONFLICT", extensions=extensions)
