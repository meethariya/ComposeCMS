from app.core.exceptions import ValidationError

from uuid import UUID
from .base import StorageType, BaseFieldType, ValidationConfig
from typing import override, Any


class DroptreeField(BaseFieldType):
    storage_type = StorageType.UUID

    @override
    @classmethod
    def validate(cls, value: Any, config: ValidationConfig) -> str:
        if (config.required) and (value is None):
            raise ValidationError("Value is required.", field="Droptree")

        if isinstance(value, UUID):
            return str(value)

        if not isinstance(value, str):
            raise ValidationError("Expected a UUID string for droplink field.")

        try:
            return str(UUID(value))
        except Exception:
            raise ValidationError("Value is not a valid UUID.")
