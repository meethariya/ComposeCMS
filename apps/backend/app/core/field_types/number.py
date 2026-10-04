import re
from typing import Any, override

from app.core.exceptions import ValidationError

from .base import BaseFieldType, StorageType, ValidationConfig


class NumberField(BaseFieldType):
    storage_type = StorageType.FLOAT

    @override
    @classmethod
    def validate(cls, value: Any, config: ValidationConfig) -> float:
        if (config.required) and (value is None):
            raise ValidationError("Value is required.", field="Number")

        if not isinstance(value, (int, float)):
            raise ValidationError("Expected a numeric value (int or float).")

        num = float(value)

        if config.min_value is not None and num < config.min_value:
            raise ValidationError(
                f"Value {num} is less than the minimum allowed value {config.min_value}."
            )

        if config.max_value is not None and num > config.max_value:
            raise ValidationError(
                f"Value {num} is greater than the maximum allowed value {config.max_value}."
            )

        if config.regex is not None:
            if not re.match(config.regex, str(value)):
                raise ValidationError(f"Value {value} does not match the required pattern.")

        return num
