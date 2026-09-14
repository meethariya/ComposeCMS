from app.core.exceptions import ValidationError

from uuid import UUID
from .base import StorageType, BaseFieldType, ValidationConfig
from typing import override, Any, Literal
from pydantic import BaseModel, HttpUrl, ValidationError as PydanticValidationError


class GeneralLinkValue(BaseModel):
    type: Literal["internal", "external"]
    url: HttpUrl | None
    reference_id: UUID | None
    title: str
    target: Literal["_self", "_blank", "_parent", "_top"] | None


class GeneralLinkField(BaseFieldType):
    storage_type = StorageType.JSON

    @override
    @classmethod
    def validate(cls, value: Any, config: ValidationConfig) -> dict[str, Any]:
        if (config.required) and (value is None):
            raise ValidationError("Value is required.", field="General Link")

        if not isinstance(value, dict):
            raise ValidationError("Expected a dictionary for general link field.")

        normalized_value = value.copy()
        reference_id = normalized_value.get("reference_id")
        if isinstance(reference_id, str):
            try:
                normalized_value["reference_id"] = UUID(reference_id)
            except ValidationError:
                pass

        try:
            gl_value = GeneralLinkValue.model_validate(
                normalized_value, strict=True, extra="forbid", by_name=True
            )
        except PydanticValidationError as e:
            raise ValidationError(f"Invalid general link value: {e}")

        if (gl_value.type == "internal") and (gl_value.reference_id is None):
            raise ValidationError("For internal links reference ID is required")

        if (gl_value.type == "external") and (gl_value.url is None):
            raise ValidationError("For external links URL is required")

        return gl_value.model_dump(mode="json")
