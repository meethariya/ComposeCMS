from datetime import datetime
from typing import Any, override

from app.core.exceptions import ValidationError

from .base import BaseFieldType, StorageType, ValidationConfig


class DateTimeField(BaseFieldType):
    storage_type = StorageType.DATETIME

    @override
    @classmethod
    def validate(cls, value: Any, config: ValidationConfig) -> str:
        if (config.required) and (value is None):
            raise ValidationError("Value is required.", field="Datetime")

        if isinstance(value, datetime):
            return value.isoformat()

        if isinstance(value, str):
            try:
                parsed = datetime.fromisoformat(value)
                return parsed.isoformat()
            except Exception as err:
                raise ValidationError("String is not a valid ISO datetime.") from err

        raise ValidationError("Expected a datetime or ISO datetime string for datetime field.")
