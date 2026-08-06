from datetime import datetime
from .base import StorageType, BaseFieldType, ValidationConfig
from typing import override, Any


class DateTimeField(BaseFieldType):
    storage_type = StorageType.DATETIME

    @override
    @classmethod
    def validate(cls, value: Any, config: ValidationConfig) -> str:
        if (config.required) and (value is None):
            raise ValueError("Value is required.")

        if isinstance(value, datetime):
            return value.isoformat()

        if isinstance(value, str):
            try:
                parsed = datetime.fromisoformat(value)
                return parsed.isoformat()
            except Exception:
                raise ValueError("String is not a valid ISO datetime.")

        raise ValueError("Expected a datetime or ISO datetime string for datetime field.")
