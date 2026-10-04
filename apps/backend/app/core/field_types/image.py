from typing import Any, override
from uuid import UUID

from pydantic import BaseModel, HttpUrl
from pydantic import ValidationError as PydanticValidationError

from app.core.exceptions import ValidationError

from .base import BaseFieldType, StorageType, ValidationConfig


class ImageValue(BaseModel):
    media_id: UUID | None = None
    image_url: HttpUrl | None = None
    alt: str | None = None


class ImageField(BaseFieldType):
    storage_type = StorageType.JSON

    @override
    @classmethod
    def validate(cls, value: Any, config: ValidationConfig) -> dict[str, Any]:

        if (config.required) and (value is None):
            raise ValidationError("Value is required.", field="Image")

        if not isinstance(value, dict):
            raise ValidationError("Expected a dictionary for image field.")

        # try to normalize string to UUID
        normalized_value = value.copy()
        media_id = normalized_value.get("media_id")
        if isinstance(media_id, str):
            try:
                normalized_value["media_id"] = UUID(media_id)
            except Exception:
                pass

        image_value = None

        try:
            image_value = ImageValue.model_validate(
                normalized_value, strict=True, extra="forbid", by_name=True
            )
        except PydanticValidationError as e:
            raise ValidationError(f"Invalid image value: {e}") from e

        if image_value.media_id is not None and image_value.image_url is not None:
            raise ValidationError("Only one of media_id or image_url should be provided.")

        if image_value.media_id is None and image_value.image_url is None:
            raise ValidationError("One of media_id or image_url must be provided.")

        if image_value.alt is None or image_value.alt.strip() == "":
            raise ValidationError("Alt text is required for the image.")

        return image_value.model_dump(mode="json")
