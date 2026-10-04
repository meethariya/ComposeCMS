from datetime import date
from typing import Any, override

from app.core.exceptions import ValidationError

from .base import BaseFieldType, StorageType, ValidationConfig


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
            except Exception as err:
                raise ValidationError("String is not a valid ISO date (YYYY-MM-DD).") from err

        raise ValidationError("Expected a date or ISO date string for date field.")
