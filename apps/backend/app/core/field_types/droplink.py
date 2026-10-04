from typing import Any, override
from uuid import UUID

from app.core.exceptions import ValidationError

from .base import BaseFieldType, StorageType, ValidationConfig


class DroplinkField(BaseFieldType):
    storage_type = StorageType.UUID

    @override
    @classmethod
    def validate(cls, value: Any, config: ValidationConfig) -> str:
        if (config.required) and (value is None):
            raise ValidationError("Value is required.", field="Droplink")

        if isinstance(value, UUID):
            return str(value)

        if not isinstance(value, str):
            raise ValidationError("Expected a UUID string for droplink field.")

        try:
            return str(UUID(value))
        except Exception as err:
            raise ValidationError("Value is not a valid UUID.") from err
