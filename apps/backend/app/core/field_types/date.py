from app.core.exceptions import ValidationError

from datetime import date
from .base import StorageType, BaseFieldType, ValidationConfig
from typing import override, Any


class DateField(BaseFieldType):
    storage_type = StorageType.DATETIME

    @override
    @classmethod
    def validate(cls, value: Any, config: ValidationConfig) -> str:
        if (config.required) and (value is None):
            raise ValidationError("Value is required.", field="Date")

        if isinstance(value, date) and not isinstance(value, (str, bytes)):
            # datetime.date is acceptable, but ensure it's not a datetime.datetime
            from datetime import datetime
            if isinstance(value, datetime):
                raise ValidationError("Expected a date without time component.")
            return value.isoformat()

        if isinstance(value, str):
            try:
                parsed = date.fromisoformat(value)
                return parsed.isoformat()
            except Exception:
                raise ValidationError("String is not a valid ISO date (YYYY-MM-DD).")

        raise ValidationError("Expected a date or ISO date string for date field.")
