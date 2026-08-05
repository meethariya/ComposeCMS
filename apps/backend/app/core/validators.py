import re

NAME_REGEX_PATTERN = r"^[a-z0-9_-]+$"
ITEM_NAME_PATTERN = re.compile(NAME_REGEX_PATTERN)

MAX_NAME_LENGTH = 255

def validate_item_name(name: str) -> str:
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
        raise ValueError("Name cannot be empty.")

    if len(name) > MAX_NAME_LENGTH:
        raise ValueError(
            f"Name cannot exceed {MAX_NAME_LENGTH} characters."
        )

    if not ITEM_NAME_PATTERN.fullmatch(name):
        raise ValueError(
            "Name may only contain lowercase letters, numbers, '-' and '_'."
        )

    return name
