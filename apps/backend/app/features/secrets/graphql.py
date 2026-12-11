from datetime import datetime
from uuid import UUID

import strawberry


@strawberry.input
class CreateSecretInput:
    key: str
    value: str | None = strawberry.UNSET


@strawberry.input
class UpdateSecretInput:
    key: str | None = strawberry.UNSET
    value: str | None = strawberry.UNSET


@strawberry.type(name="Secret")
class SecretType:
    id: UUID

    key: str
    value: str

    created_at: datetime
    updated_at: datetime
