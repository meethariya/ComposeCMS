import re
import json
from typing import Any, Callable
from app.core import field_types
from .field_types.base import StorageType, ValidationConfig
from .exceptions import ValidationError

NAME_REGEX_PATTERN = r"^[a-z0-9_-]+$"
ITEM_NAME_PATTERN = re.compile(NAME_REGEX_PATTERN)

RENDERING_REGEX_PATTERN = r"^[A-Za-z_]+$"
RENDERING_NAME_PATTERN = re.compile(RENDERING_REGEX_PATTERN)

DYNAMIC_PLACEHOLDER_SEPARATOR = "##"
PLACEMENT_SORT_GAP = 1000

MAX_NAME_LENGTH = 255

KNOWN_FIELDS:dict[str, type[field_types.BaseFieldType]] = {
    "checkbox": field_types.CheckboxField,
    "date": field_types.DateField,
    "datetime": field_types.DateTimeField,
    "droplink": field_types.DroplinkField,
    "droptree": field_types.DroptreeField,
    "file": field_types.FileField,
    "general_link": field_types.GeneralLinkField,
    "image": field_types.ImageField,
    "integer": field_types.IntegerField,
    "multi_line_text": field_types.MultiLineTextField,
    "multilist":field_types.MultilistField,
    "number": field_types.NumberField,
    "rich_text": field_types.RichTextField,
    "single_line_text": field_types.SingleLineTextField,
    "treelist": field_types.TreelistField
}

def _validate_json(field_value: Any, config: ValidationConfig) -> dict | list:
    if not isinstance(field_value, (dict, list)):
        try:
            field_value = json.loads(field_value)
        except Exception as e:
            raise ValidationError(f"Unable to parse JSON value: {field_value}")
    return field_value

STORAGE_VALIDATORS: dict[StorageType, Callable[[Any, ValidationConfig], Any]] = {
    StorageType.STRING: field_types.MultiLineTextField.validate,
    StorageType.BOOLEAN: field_types.CheckboxField.validate,
    StorageType.DATETIME: field_types.DateTimeField.validate,
    StorageType.FLOAT: field_types.NumberField.validate,
    StorageType.INTEGER: field_types.IntegerField.validate,
    StorageType.UUID: field_types.DroplinkField.validate,
    StorageType.JSON: _validate_json
}

def validate_node_name(name: str) -> str:
    """
    Validate and normalize an item name.

    Rules:
    - lowercase letters
    - numbers
    - hyphen (-)
    - underscore (_)
    """

    name = name.strip()

    if not name:
        raise ValidationError("Name cannot be empty.")

    if len(name) > MAX_NAME_LENGTH:
        raise ValidationError(
            f"Name cannot exceed {MAX_NAME_LENGTH} characters."
        )

    if not ITEM_NAME_PATTERN.fullmatch(name):
        raise ValidationError(
            "Name may only contain lowercase letters, numbers, '-' and '_'."
        )

    return name

def validate_rendering_name(name: str) -> str:
    """
    Validate and normalize an rendering name.

    Rules:
    - Uppercase/Lowercase letters
    - underscore (_)
    """

    name = name.strip()

    if not name:
        raise ValidationError("Name cannot be empty.")

    if len(name) > MAX_NAME_LENGTH:
        raise ValidationError(
            f"Name cannot exceed {MAX_NAME_LENGTH} characters."
        )

    if not RENDERING_NAME_PATTERN.fullmatch(name):
        raise ValidationError(
            "Name may only contain letters, and '_'."
        )

    return name

def validate_field_value(
        field_key: str,
        field_value: Any,
        storage_type: StorageType,
        config: ValidationConfig
    ) -> Any:
    """Validates any known or unknown fields, parses it and returns value of that type"""
    if field_value is None:
        if config.required:
            raise ValidationError("Value is required.", field=field_key)
        return None

    validator = KNOWN_FIELDS.get(field_key, None)
    if validator:
        return validator.validate(field_value, config)

    return STORAGE_VALIDATORS[storage_type](field_value, config)
