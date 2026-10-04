import re
from typing import Any, override

from app.core.exceptions import ValidationError

from .base import BaseFieldType, StorageType, ValidationConfig


class MultiLineTextField(BaseFieldType):
    storage_type = StorageType.STRING

    @override
    @classmethod
    def validate(cls, value: Any, config: ValidationConfig) -> str:
        if (config.required) and (value is None):
            raise ValidationError("Value is required.", field="Multi line text")

        if not isinstance(value, str):
            raise ValidationError("Expected a string for multi-line text field.")

        if config.min_length is not None and len(value) < config.min_length:
            raise ValidationError(
                f"Text length {len(value)} is shorter than minimum allowed {config.min_length}."
            )

        if config.max_length is not None and len(value) > config.max_length:
            raise ValidationError(
                f"Text length {len(value)} is greater than maximum allowed {config.max_length}."
            )

        if config.regex is not None:
            if not re.match(config.regex, str(value)):
                raise ValidationError(f"Value {value} does not match the required pattern.")

        return value
