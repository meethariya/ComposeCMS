from typing import NotRequired, ReadOnly, TypedDict

from app.core.field_types.base import StorageType

STORAGE_TYPE_BY_NAME = {
    "string": StorageType.STRING,
    "boolean": StorageType.BOOLEAN,
    "integer": StorageType.INTEGER,
    "float": StorageType.FLOAT,
    "datetime": StorageType.DATETIME,
    "json": StorageType.JSON,
    "uuid": StorageType.UUID,
}

DEFAULT_FIELD_TYPES: list[dict[str, str]] = [
    {
        "name": "single_line_text",
        "display_name": "Single-Line Text",
        "description": "A single line of text.",
        "storage_type": "string",
    },
    {
        "name": "multi_line_text",
        "display_name": "Multi-Line Text",
        "description": "Multiple lines of text.",
        "storage_type": "string",
    },
    {
        "name": "rich_text",
        "display_name": "Rich Text",
        "description": "Rich text with HTML content.",
        "storage_type": "string",
    },
    {
        "name": "checkbox",
        "display_name": "Checkbox",
        "description": "A boolean checkbox field.",
        "storage_type": "boolean",
    },
    {
        "name": "integer",
        "display_name": "Integer",
        "description": "An integer field.",
        "storage_type": "integer",
    },
    {
        "name": "number",
        "display_name": "Number",
        "description": "A floating point number.",
        "storage_type": "float",
    },
    {
        "name": "date",
        "display_name": "Date",
        "description": "A date field.",
        "storage_type": "datetime",
    },
    {
        "name": "datetime",
        "display_name": "DateTime",
        "description": "A datetime field.",
        "storage_type": "datetime",
    },
    {
        "name": "image",
        "display_name": "Image",
        "description": "An image field.",
        "storage_type": "json",
    },
    {
        "name": "general_link",
        "display_name": "General Link",
        "description": "A general link field.",
        "storage_type": "json",
    },
    {
        "name": "file",
        "display_name": "File",
        "description": "A file upload field.",
        "storage_type": "json",
    },
    {
        "name": "droplink",
        "display_name": "Droplink",
        "description": "A droplink to another item.",
        "storage_type": "uuid",
    },
    {
        "name": "droptree",
        "display_name": "Droptree",
        "description": "A droptree to another item.",
        "storage_type": "uuid",
    },
    {
        "name": "multilist",
        "display_name": "Multilist",
        "description": "A multilist of linked items.",
        "storage_type": "json",
    },
    {
        "name": "treelist",
        "display_name": "Treelist",
        "description": "A treelist of linked items.",
        "storage_type": "json",
    },
]

EXCLUDED_TABLES = {"alembic_version"}

MODES = ["CLEAN", "PATCH"]


def normalize_seed_name(value: str) -> str:
    normalized = value.strip().lower().replace(" ", "-")
    return "-".join(part for part in normalized.split("-") if part)


def template_field_definitions(
    project_name: str,
) -> dict[str, list[tuple[str, list[tuple[str, str]]]]]:
    """Field groups and field types for the templates owned by this seeder."""
    return {
        "system/seo": [
            (
                "Metadata",
                [
                    ("Meta Title", "single_line_text"),
                    ("Meta Description", "multi_line_text"),
                    ("Meta Keywords", "single_line_text"),
                ],
            ),
            (
                "Social",
                [
                    ("Open Graph Title", "single_line_text"),
                    ("Open Graph Description", "multi_line_text"),
                    ("Open Graph Image", "image"),
                    ("Twitter Card Type", "single_line_text"),
                ],
            ),
        ],
        "system/page": [
            (
                "Content",
                [
                    ("Page Title", "single_line_text"),
                    ("Page Content", "rich_text"),
                    ("Featured Image", "image"),
                ],
            ),
            (
                "Navigation",
                [
                    ("Show in Navigation", "checkbox"),
                    ("Navigation Order", "integer"),
                ],
            ),
        ],
        "feature/image/image": [("Image", [("Image", "image"), ("Alt Text", "single_line_text")])],
        "feature/title/title": [
            ("Content", [("Text", "single_line_text"), ("Level", "single_line_text")])
        ],
        "feature/rich-text/rich-text": [("Content", [("Text", "rich_text")])],
        "feature/background-container/background-container": [
            ("Styling", [("Background Color", "single_line_text"), ("Padding", "number")])
        ],
        "feature/media-text/media-text": [
            (
                "Content",
                [("Title", "single_line_text"), ("Description", "multi_line_text")],
            ),
            ("Media", [("Image", "image"), ("Image Position", "single_line_text")]),
        ],
        "feature/column-control/column-control": [
            ("Configuration", [("Columns", "integer"), ("Column Gap", "number")])
        ],
        f"{project_name}/home": [
            (
                "Hero",
                [
                    ("Hero Title", "single_line_text"),
                    ("Hero Description", "multi_line_text"),
                    ("Hero Image", "image"),
                    ("Hero CTA", "general_link"),
                ],
            ),
        ],
        f"{project_name}/article": [
            (
                "Article Details",
                [
                    ("Author", "droplink"),
                    ("Publication Date", "datetime"),
                    ("Reading Time", "integer"),
                    ("Article Body", "rich_text"),
                ],
            ),
        ],
        f"{project_name}/author": [
            (
                "Profile",
                [
                    ("Full Name", "single_line_text"),
                    ("Biography", "rich_text"),
                    ("Profile Picture", "image"),
                    ("Email", "single_line_text"),
                ],
            ),
        ],
    }


class RenderingDefinition(TypedDict):
    name: ReadOnly[str]
    display_name: ReadOnly[str]
    description: ReadOnly[str]
    sort_order: ReadOnly[int]
    component_name: ReadOnly[str]
    datasource_template_path: NotRequired[ReadOnly[str]]
    parameters_template_path: NotRequired[ReadOnly[str]]
    placeholder_keys: ReadOnly[list[str]]


def rendering_definitions() -> list[RenderingDefinition]:
    return [
        {
            "name": "image",
            "display_name": "Image",
            "description": "A rendering that displays an image.",
            "sort_order": 0,
            "component_name": "Image",
            "datasource_template_path": "image/image",
            "placeholder_keys": [],
        },
        {
            "name": "title",
            "display_name": "Title",
            "description": "A rendering that displays a title.",
            "sort_order": 100,
            "component_name": "Title",
            "datasource_template_path": "title/title",
            "placeholder_keys": [],
        },
        {
            "name": "rich-text",
            "display_name": "Rich Text",
            "description": "A rendering that displays rich text.",
            "sort_order": 200,
            "component_name": "RichText",
            "datasource_template_path": "rich-text/rich-text",
            "placeholder_keys": [],
        },
        {
            "name": "background-container",
            "display_name": "Background Container",
            "description": "A rendering that displays a background container.",
            "sort_order": 300,
            "component_name": "BackgroundContainer",
            "datasource_template_path": "background-container/background-container",
            "placeholder_keys": ["background-container"],
        },
        {
            "name": "media-text",
            "display_name": "Media Text",
            "description": "A rendering that displays media and text.",
            "sort_order": 400,
            "component_name": "MediaText",
            "datasource_template_path": "media-text/media-text",
            "placeholder_keys": [],
        },
        {
            "name": "column-control",
            "display_name": "Column Control",
            "description": "A rendering that displays a column control.",
            "sort_order": 500,
            "component_name": "ColumnControl",
            "datasource_template_path": "column-control/column-control",
            "placeholder_keys": [
                "column-control-1"
                "column-control-2"
                "column-control-3"
                "column-control-4"
                "column-control-5"
                "column-control-6"
                "column-control-7"
                "column-control-8"
                "column-control-9"
                "column-control-10"
                "column-control-11"
                "column-control-12"
            ],
        },
    ]
