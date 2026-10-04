import re
from typing import Any, override

import bleach

from app.core.exceptions import ValidationError

from .base import BaseFieldType, StorageType, ValidationConfig


class RichTextField(BaseFieldType):
    """Rich text allows HTML; validation ensures the HTML is well-formed."""

    storage_type = StorageType.STRING

    @classmethod
    def _validate_and_sanitize_html(cls, html_content: str):
        # Allow a broad set of HTML5 tags that are generally safe for rich text,
        # Exclude dangerous tags such as <script>, <iframe>, <object>, <embed>, and <form>.
        allowed_tags = [
            # structural / sections
            "p",
            "div",
            "section",
            "article",
            "header",
            "footer",
            "nav",
            "main",
            "aside",
            # headings
            "h1",
            "h2",
            "h3",
            "h4",
            "h5",
            "h6",
            # text semantics
            "span",
            "pre",
            "code",
            "blockquote",
            "cite",
            "q",
            "small",
            "strong",
            "em",
            "b",
            "i",
            "u",
            "sub",
            "sup",
            "mark",
            "del",
            "ins",
            # lists
            "ul",
            "ol",
            "li",
            # inline / phrasing
            "a",
            "br",
            "wbr",
            "hr",
            # tables
            "table",
            "thead",
            "tbody",
            "tfoot",
            "tr",
            "th",
            "td",
            "caption",
            "colgroup",
            "col",
            # images / media
            "img",
            "figure",
            "figcaption",
            "picture",
            "source",
            "video",
            "audio",
            # forms of grouping
            "details",
            "summary",
            # misc
            "time",
            "address",
            "kbd",
            "samp",
            "var",
        ]

        # Attributes: allow common global attributes and a safe subset for specific tags.
        # Use 'data-*' and 'aria-*' to permit data and accessibility attributes.
        allowed_attributes = {
            "*": ["class", "id", "title", "aria-hidden", "aria-label", "role", "data-*"],
            "a": ["href", "title", "target", "rel"],
            "img": ["src", "alt", "title", "width", "height"],
            "video": ["src", "controls", "width", "height", "poster"],
            "source": ["src", "type"],
            "audio": ["src", "controls"],
            "th": ["scope"],
        }

        # Allowed protocols for URLs
        allowed_protocols = ["http", "https", "mailto", "tel", "data"]

        # Clean the HTML to remove any malicious code/scripts. Use a conservative
        # style whitelist and strip disallowed tags/attributes/comments.
        cleaned_html = bleach.clean(
            html_content,
            tags=allowed_tags,
            attributes=allowed_attributes,
            protocols=allowed_protocols,
            strip=True,
            strip_comments=True,
        )

        return cleaned_html

    @override
    @classmethod
    def validate(cls, value: Any, config: ValidationConfig) -> str:
        if (config.required) and (value is None):
            raise ValidationError("Value is required.", field="Richtext")

        if not isinstance(value, str):
            raise ValidationError("Expected a string for rich text field.")

        if config.min_length is not None and len(value) < config.min_length:
            raise ValidationError(
                f"Text length {len(value)} is shorter than minimum allowed {config.min_length}."
            )

        if config.max_length is not None and len(value) > config.max_length:
            raise ValidationError(
                f"Text length {len(value)} is greater than maximum allowed {config.max_length}."
            )

        try:
            value = RichTextField._validate_and_sanitize_html(value)
        except ValueError as e:
            raise ValidationError(str(e)) from e

        if config.regex is not None:
            if not re.search(config.regex, value):
                raise ValidationError("Value does not match the required pattern.")

        return value
