from .base import StorageType, BaseFieldType, ValidationConfig
from typing import override, Any
from pydantic import BaseModel, HttpUrl, ValidationError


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
            raise ValueError("Value is required.")

        if not isinstance(value, dict):
            raise ValueError("Expected a dictionary for file field.")

        try:
            file_value = FileValue.model_validate(value, strict=True, extra="forbid", by_name=True)
        except ValidationError as e:
            raise ValueError(f"Invalid file value: {e}")

        if not file_value.filename or file_value.filename.strip() == "":
            raise ValueError("Filename is required for file field.")

        if file_value.file_url is None:
            raise ValueError("file_url is required for file field.")

        return file_value.model_dump(mode="json")
