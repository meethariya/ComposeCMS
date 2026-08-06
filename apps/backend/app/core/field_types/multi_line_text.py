import re
from .base import StorageType, BaseFieldType, ValidationConfig
from typing import override, Any


class MultiLineTextField(BaseFieldType):
    storage_type = StorageType.STRING

    @override
    @classmethod
    def validate(cls, value: Any, config: ValidationConfig) -> str:
        if (config.required) and (value is None):
            raise ValueError("Value is required.")

        if not isinstance(value, str):
            raise ValueError("Expected a string for multi-line text field.")

        if config.min_length is not None and len(value) < config.min_length:
            raise ValueError(f"Text length {len(value)} is shorter than minimum allowed {config.min_length}.")

        if config.max_length is not None and len(value) > config.max_length:
            raise ValueError(f"Text length {len(value)} is greater than maximum allowed {config.max_length}.")

        if config.regex is not None:
            if not re.match(config.regex, str(value)):
                raise ValueError(f"Value {value} does not match the required pattern.")

        return value
