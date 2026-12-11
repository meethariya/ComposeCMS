from typing import TYPE_CHECKING
from uuid import UUID

import strawberry
from strawberry import Info

from .graphql import CreateSecretInput, SecretType, UpdateSecretInput

if TYPE_CHECKING:
    from app.graphql import Context


@strawberry.type
class SecretQuery:
    @strawberry.field
    async def secret(
        self,
        info: Info["Context"],
        key: str | None = None,
        id: UUID | None = None,
    ) -> "SecretType | None":
        if id is not None:
            return await info.context.services.secret.get_by_id(id)
        elif key is not None:
            return await info.context.services.secret.get_by_key(key)
        else:
            return None

    @strawberry.field
    async def secrets(
        self,
        info: Info["Context"],
    ) -> "list[SecretType]":
        return await info.context.services.secret.get_all()


@strawberry.type
class SecretMutation:
    @strawberry.mutation
    async def create_secret(
        self, info: Info["Context"], input: "CreateSecretInput"
    ) -> "SecretType":
        return await info.context.services.secret.create(input)

    @strawberry.mutation
    async def update_secret(
        self,
        info: Info["Context"],
        id: UUID,
        input: "UpdateSecretInput",
    ) -> "SecretType | None":
        return await info.context.services.secret.update(id, input)

    @strawberry.mutation
    async def delete_secret(self, info: Info["Context"], id: UUID | None, key: str | None) -> bool:
        return await info.context.services.secret.delete(id, key)

    @strawberry.mutation
    def request_editor_token(self, info: Info["Context"], secret: str, audience: str) -> str | None:
        return info.context.services.secret.request_editor_token(secret, audience)
