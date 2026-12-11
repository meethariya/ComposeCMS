from .graphql import SecretType
from .models import Secret


def secret_model_to_type(model: Secret) -> SecretType:
    return SecretType(
        id=model.id,
        key=model.key,
        value=model.value,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )
