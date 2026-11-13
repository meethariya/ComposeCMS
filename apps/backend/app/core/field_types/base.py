from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

import strawberry


@strawberry.enum
class PublishStatus(StrEnum):
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


@strawberry.enum
class StorageType(StrEnum):
    STRING = "string"
    INTEGER = "integer"
    FLOAT = "float"
    BOOLEAN = "boolean"
    JSON = "json"
    DATETIME = "datetime"
    UUID = "uuid"


@strawberry.enum
class NodeType(StrEnum):
    FOLDER = "folder"
    ITEM = "item"
    TEMPLATE = "template"
    TEMPLATE_FIELD = "template_field"
    TEMPLATE_FIELD_GROUP = "template_field_group"
    MEDIA = "media"
    RENDERING = "rendering"
    PLACEHOLDER = "placeholder"
    LAYOUT = "layout"
    SITE = "site"


@dataclass(frozen=True)
class ValidationConfig:
    required: bool
    min_length: int | None
    max_length: int | None
    regex: str | None
    min_value: float | None
    max_value: float | None


class BaseFieldType(ABC):
    """Base abstract class for the field types"""

    storage_type: StorageType

    @classmethod
    @abstractmethod
    def validate(cls, value: Any, config: ValidationConfig) -> Any:
        """Validate and normalize the value."""
        raise NotImplementedError
