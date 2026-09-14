from app.core.exceptions import ValidationError

from .base import StorageType, BaseFieldType, ValidationConfig
from typing import Literal, override, Any

from pydantic import BaseModel, HttpUrl, ValidationError as PydanticValidationError

class ImageValue(BaseModel):
    source: Literal["url", "base64"] = "url"
    image_url: HttpUrl | None
    image_base64: str | None
    alt: str
    width: int | None
    height: int | None
    ratio: float | None


class ImageField(BaseFieldType):
    storage_type = StorageType.JSON

    @override
    @classmethod
    def validate(cls, value: Any, config: ValidationConfig) -> dict[str, Any]:

        if (config.required) and (value is None):
            raise ValidationError("Value is required.", field="Image")

        if not isinstance(value, dict):
            raise ValidationError("Expected a dictionary for image field.")

        image_value = None

        try:
            image_value = ImageValue.model_validate(value, strict=True, extra="forbid", by_name=True)
        except PydanticValidationError as e:
            raise ValidationError(f"Invalid image value: {e}")

        if image_value.image_base64 is not None and image_value.image_url is not None:
            raise ValidationError("Only one of image_base64 or image_url should be provided.")

        if image_value.image_base64 is None and image_value.image_url is None:
            raise ValidationError("One of image_base64 or image_url must be provided.")

        if image_value.alt is None or image_value.alt.strip() == "":
            raise ValidationError("Alt text is required for the image.")

        return image_value.model_dump(mode="json")
