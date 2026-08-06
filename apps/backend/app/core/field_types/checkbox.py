from .base import StorageType, BaseFieldType, ValidationConfig
from typing import override, Any


class CheckboxField(BaseFieldType):
    storage_type = StorageType.BOOLEAN

    @override
    @classmethod
    def validate(cls, value: Any, config: ValidationConfig) -> bool:
        if (config.required) and (value is None):
            raise ValueError("Value is required.")

        if not isinstance(value, bool):
            raise ValueError("Expected a boolean value for checkbox field.")

        return value
