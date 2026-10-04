from typing import Any, override

from pydantic import BaseModel, HttpUrl
from pydantic import ValidationError as PydanticValidationError

from app.core.exceptions import ValidationError

from .base import BaseFieldType, StorageType, ValidationConfig


class FileValue(BaseModel):
    file_url: HttpUrl
    filename: str
    size: int | None
    mime_type: str | None


class FileField(BaseFieldType):
    storage_type = StorageType.JSON

    @override
    @classmethod
    def validate(cls, value: Any, config: ValidationConfig) -> dict[str, Any]:
        if (config.required) and (value is None):
            raise ValidationError("Value is required.", field="File")

        if not isinstance(value, dict):
            raise ValidationError("Expected a dictionary for file field.")

        try:
            file_value = FileValue.model_validate(value, strict=True, extra="forbid", by_name=True)
        except PydanticValidationError as e:
            raise ValidationError(f"Invalid file value: {e}", field="file") from e

        if not file_value.filename or file_value.filename.strip() == "":
            raise ValidationError("Filename is required for file field.")

        if file_value.file_url is None:
            raise ValidationError("file_url is required for file field.")

        return file_value.model_dump(mode="json")
