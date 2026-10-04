from typing import Any, override
from uuid import UUID

from app.core.exceptions import ValidationError

from .base import BaseFieldType, StorageType, ValidationConfig


class MultilistField(BaseFieldType):
    storage_type = StorageType.JSON

    @override
    @classmethod
    def validate(cls, value: Any, config: ValidationConfig) -> list[str]:
        if (config.required) and (value is None):
            raise ValidationError("Value is required.", field="Multilist")

        if not isinstance(value, list):
            raise ValidationError("Expected a list of UUIDs for multilist field.")

        if config.min_length is not None and len(value) < config.min_length:
            raise ValidationError(
                f"List length {len(value)} is shorter than minimum allowed {config.min_length}."
            )

        if config.max_length is not None and len(value) > config.max_length:
            raise ValidationError(
                f"List length {len(value)} is greater than maximum allowed {config.max_length}."
            )

        parsed_ids: list[str] = []
        for v in value:
            if isinstance(v, UUID):
                parsed_ids.append(str(v))
                continue
            if not isinstance(v, str):
                raise ValidationError("Each item in multilist must be a UUID string.")
            try:
                parsed = UUID(v)
                parsed_ids.append(str(parsed))
            except Exception as err:
                raise ValidationError(f"Value {v} is not a valid UUID in multilist.") from err

        return parsed_ids
