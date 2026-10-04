from typing import Any, override

from app.core.exceptions import ValidationError

from .base import BaseFieldType, StorageType, ValidationConfig


class CheckboxField(BaseFieldType):
    storage_type = StorageType.BOOLEAN

    @override
    @classmethod
    def validate(cls, value: Any, config: ValidationConfig) -> bool:
        if (config.required) and (value is None):
            raise ValidationError("Value is required", field="Checkbox")

        if not isinstance(value, bool):
            raise ValidationError("Expected a boolean value for checkbox field.")

        return value
