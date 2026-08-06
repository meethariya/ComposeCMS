from uuid import UUID
from .base import StorageType, BaseFieldType, ValidationConfig
from typing import override, Any


class MultilistField(BaseFieldType):
    storage_type = StorageType.JSON

    @override
    @classmethod
    def validate(cls, value: Any, config: ValidationConfig) -> list[str]:
        if (config.required) and (value is None):
            raise ValueError("Value is required.")

        if not isinstance(value, list):
            raise ValueError("Expected a list of UUIDs for multilist field.")

        if config.min_length is not None and len(value) < config.min_length:
            raise ValueError(f"List length {len(value)} is shorter than minimum allowed {config.min_length}.")

        if config.max_length is not None and len(value) > config.max_length:
            raise ValueError(f"List length {len(value)} is greater than maximum allowed {config.max_length}.")

        parsed_ids: list[str] = []
        for v in value:
            if isinstance(v, UUID):
                parsed_ids.append(str(v))
                continue
            if not isinstance(v, str):
                raise ValueError("Each item in multilist must be a UUID string.")
            try:
                parsed = UUID(v)
                parsed_ids.append(str(parsed))
            except Exception:
                raise ValueError(f"Value {v} is not a valid UUID in multilist.")

        return parsed_ids
