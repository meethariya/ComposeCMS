import re
from typing import Any, override

from app.core.exceptions import ValidationError

from .base import BaseFieldType, StorageType, ValidationConfig


class IntegerField(BaseFieldType):
    storage_type = StorageType.INTEGER

    @override
    @classmethod
    def validate(cls, value: Any, config: ValidationConfig) -> int:
        if (config.required) and (value is None):
            raise ValidationError("Value is required.", field="Integer")

        if not isinstance(value, int):
            raise ValidationError("Expected an integer.")

        if config.min_value is not None and value < config.min_value:
            raise ValidationError(
                f"Value {value} is less than the minimum allowed value {config.min_value}."
            )

        if config.max_value is not None and value > config.max_value:
            raise ValidationError(
                f"Value {value} is greater than the maximum allowed value {config.max_value}."
            )

        if config.regex is not None:
            if not re.match(config.regex, str(value)):
                raise ValidationError(f"Value {value} does not match the required pattern.")

        return value
