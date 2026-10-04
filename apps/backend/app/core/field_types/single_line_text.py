import re
from typing import Any, override

from app.core.exceptions import ValidationError

from .base import BaseFieldType, StorageType, ValidationConfig


class SingleLineTextField(BaseFieldType):
    storage_type = StorageType.STRING

    @override
    @classmethod
    def validate(cls, value: Any, config: ValidationConfig) -> str:
        if (config.required) and (value is None):
            raise ValidationError("Value is required.", field="Single line text")

        if not isinstance(value, str):
            raise ValidationError("Expected a string for single-line text field.")

        if "\n" in value or "\r" in value:
            raise ValidationError("Single-line text must not contain newline characters.")

        if config.min_length is not None and len(value) < config.min_length:
            raise ValidationError(
                f"Text length {len(value)} is shorter than minimum allowed {config.min_length}."
            )

        if config.max_length is not None and len(value) > config.max_length:
            raise ValidationError(
                f"Text length {len(value)} is greater than maximum allowed {config.max_length}."
            )

        if config.regex is not None:
            if not re.match(config.regex, value):
                raise ValidationError("Value does not match the required pattern.")

        return value
