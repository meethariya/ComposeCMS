import hmac
from typing import TYPE_CHECKING
from uuid import UUID

from strawberry import UNSET

from app.core.config import settings
from app.core.exceptions import NotFoundError, ValidationError

from .mapper import secret_model_to_type
from .models import Secret
from .token import create_editor_token
from .util import generate_secret, hash_secret

if TYPE_CHECKING:
    from .graphql import CreateSecretInput, SecretType, UpdateSecretInput
    from .repository import SecretRepository


class SecretService:
    def __init__(
        self,
        secret_repository: SecretRepository,
    ):
        self.secret_repository = secret_repository

    async def create(self, input: CreateSecretInput) -> SecretType:
        value = (
            input.value
            if input.value is not None and input.value is not UNSET
            else generate_secret()
        )
        secret = await self.secret_repository.create(
            Secret(
                key=input.key,
                value=hash_secret(value, settings.composecms_secret_pepper.get_secret_value()),
            )
        )
        await self.secret_repository.db.commit()

        return secret_model_to_type(secret)

    async def get_by_id(self, id: UUID) -> SecretType | None:
        secret = await self.secret_repository.get_by_id(id)

        if not secret:
            return None

        return secret_model_to_type(secret)

    async def get_all(self) -> list[SecretType]:
        secrets = await self.secret_repository.get_all()

        return [secret_model_to_type(secret) for secret in secrets]

    async def get_by_key(self, key: str) -> SecretType | None:
        secret = await self.secret_repository.get_by_key(key)
        if secret is None:
            return None
        return secret_model_to_type(secret)

    async def update(self, id: UUID, input: UpdateSecretInput) -> SecretType | None:
        secret = await self.secret_repository.get_by_id(id)
        if secret is None:
            raise NotFoundError("Secret not found", field="Secret")

        if input.key:
            secret.key = input.key

        if input.value is not UNSET:
            value = input.value if input.value is not None else generate_secret()
            secret.value = hash_secret(value, settings.composecms_secret_pepper.get_secret_value())

        secret = await self.secret_repository.update(secret)

        await self.secret_repository.db.commit()

        return secret_model_to_type(secret)

    async def delete(self, id: UUID | None, key: str | None) -> bool:
        if id is not None:
            secret = await self.secret_repository.get_by_id(id)
            if not secret:
                return False

            await self.secret_repository.delete(secret)
        elif key is not None:
            await self.secret_repository.delete_by_key(key)
        else:
            raise ValidationError("Provide either id or key to delete the secret.")

        await self.secret_repository.db.commit()

        return True

    def request_editor_token(self, secret: str, audience: str) -> str | None:
        signing_secret = settings.editing_secret.get_secret_value()

        if not hmac.compare_digest(secret, signing_secret):
            return None

        return create_editor_token(signing_secret, audience, expires_in=60)
