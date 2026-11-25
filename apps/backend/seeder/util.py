from dataclasses import dataclass, field
from typing import Any, NotRequired, ReadOnly, TypedDict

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
                "column-control-1",
                "column-control-2",
                "column-control-3",
                "column-control-4",
                "column-control-5",
                "column-control-6",
                "column-control-7",
                "column-control-8",
                "column-control-9",
                "column-control-10",
                "column-control-11",
                "column-control-12",
            ],
        },
    ]


LOCALE_DEFINITIONS = (
    {
        "language_name": "English",
        "native_name": "English",
        "language_code": "en",
        "locale_code": "en-us",
        "locale_name": "English (United States)",
    },
    {
        "language_name": "English",
        "native_name": "English",
        "language_code": "en",
        "locale_code": "en-gb",
        "locale_name": "English (United Kingdom)",
    },
    {
        "language_name": "Hindi",
        "native_name": "हिन्दी",
        "language_code": "hi",
        "locale_code": "hi-in",
        "locale_name": "Hindi (India)",
    },
    {
        "language_name": "Chinese",
        "native_name": "中文",
        "language_code": "zh",
        "locale_code": "zh-cn",
        "locale_name": "Chinese (Simplified, China)",
    },
    {
        "language_name": "Spanish",
        "native_name": "español",
        "language_code": "es",
        "locale_code": "es-es",
        "locale_name": "Spanish (Spain)",
    },
    {
        "language_name": "Spanish",
        "native_name": "español",
        "language_code": "es",
        "locale_code": "es-mx",
        "locale_name": "Spanish (Mexico)",
    },
    {
        "language_name": "French",
        "native_name": "français",
        "language_code": "fr",
        "locale_code": "fr-fr",
        "locale_name": "French (France)",
    },
    {
        "language_name": "German",
        "native_name": "Deutsch",
        "language_code": "de",
        "locale_code": "de-de",
        "locale_name": "German (Germany)",
    },
    {
        "language_name": "Portuguese",
        "native_name": "português",
        "language_code": "pt",
        "locale_code": "pt-br",
        "locale_name": "Portuguese (Brazil)",
    },
    {
        "language_name": "Japanese",
        "native_name": "日本語",
        "language_code": "ja",
        "locale_code": "ja-jp",
        "locale_name": "Japanese (Japan)",
    },
)


class DatasourceFieldDefinition(TypedDict):
    group: ReadOnly[str]
    name: ReadOnly[str]
    value: ReadOnly[Any]


class DatasourceDefinition(TypedDict):
    component_name: ReadOnly[str]
    name: ReadOnly[str]
    display_name: ReadOnly[str]
    description: ReadOnly[str]
    sort_order: ReadOnly[int]
    fields: ReadOnly[list[DatasourceFieldDefinition]]


def datasources_definitions(project_name: str) -> list[DatasourceDefinition]:
    return [
        {
            "component_name": "BackgroundContainer",
            "name": "hero-background",
            "display_name": "Hero Background",
            "description": "Background styling for the homepage hero section.",
            "sort_order": 0,
            "fields": [
                {"group": "Styling", "name": "Background Color", "value": "#F1F5F9"},
                {"group": "Styling", "name": "Padding", "value": 64},
            ],
        },
        {
            "component_name": "Title",
            "name": "hero-title",
            "display_name": "Hero Title",
            "description": "Homepage hero heading.",
            "sort_order": 100,
            "fields": [
                {"group": "Content", "name": "Text", "value": f"Welcome to {project_name}"},
                {"group": "Content", "name": "Level", "value": "h1"},
            ],
        },
        {
            "component_name": "RichText",
            "name": "hero-description",
            "display_name": "Hero Description",
            "description": "Introduction displayed in the homepage hero.",
            "sort_order": 200,
            "fields": [
                {
                    "group": "Content",
                    "name": "Text",
                    "value": (
                        "<p>A place to explore ideas, discover possibilities "
                        f"and experience what {project_name} has to offer.</p>"
                    ),
                }
            ],
        },
        {
            "component_name": "MediaText",
            "name": "introduction",
            "display_name": "Introduction",
            "description": "Homepage introduction section.",
            "sort_order": 300,
            "fields": [
                {"group": "Content", "name": "Title", "value": f"Discover {project_name}"},
                {
                    "group": "Content",
                    "name": "Description",
                    "value": (
                        "Explore what makes this project useful. "
                        "A simple introduction to its purpose and vision."
                    ),
                },
                {"group": "Media", "name": "Image", "value": "MEDIA:introduction.jpg"},
                {"group": "Media", "name": "Image Position", "value": "left"},
            ],
        },
        {
            "component_name": "ColumnControl",
            "name": "features",
            "display_name": "Features",
            "description": "Three-column homepage features section.",
            "sort_order": 400,
            "fields": [
                {"group": "Configuration", "name": "Columns", "value": 3},
                {"group": "Configuration", "name": "Column Gap", "value": 24},
            ],
        },
        {
            "component_name": "Image",
            "name": "feature-1-image",
            "display_name": "Simplicity Image",
            "description": "Image representing simplicity.",
            "sort_order": 500,
            "fields": [
                {"group": "Image", "name": "Image", "value": "MEDIA:productivity.jpg"},
                {"group": "Image", "name": "Alt Text", "value": "Simplicity"},
            ],
        },
        {
            "component_name": "Title",
            "name": "feature-1-title",
            "display_name": "Simplicity Title",
            "description": "Title for the simplicity feature.",
            "sort_order": 600,
            "fields": [
                {"group": "Content", "name": "Text", "value": "Simplicity"},
                {"group": "Content", "name": "Level", "value": "h3"},
            ],
        },
        {
            "component_name": "RichText",
            "name": "feature-1-description",
            "display_name": "Simplicity Description",
            "description": "Description for the simplicity feature.",
            "sort_order": 700,
            "fields": [
                {
                    "group": "Content",
                    "name": "Text",
                    "value": "<p>Designed with clarity in mind.</p>",
                }
            ],
        },
        {
            "component_name": "Image",
            "name": "feature-2-image",
            "display_name": "Flexibility Image",
            "description": "Image representing flexibility.",
            "sort_order": 800,
            "fields": [
                {"group": "Image", "name": "Image", "value": "MEDIA:nature.jpg"},
                {"group": "Image", "name": "Alt Text", "value": "Flexibility"},
            ],
        },
        {
            "component_name": "Title",
            "name": "feature-2-title",
            "display_name": "Flexibility Title",
            "description": "Title for the flexibility feature.",
            "sort_order": 900,
            "fields": [
                {"group": "Content", "name": "Text", "value": "Flexibility"},
                {"group": "Content", "name": "Level", "value": "h3"},
            ],
        },
        {
            "component_name": "RichText",
            "name": "feature-2-description",
            "display_name": "Flexibility Description",
            "description": "Description for the flexibility feature.",
            "sort_order": 1000,
            "fields": [
                {
                    "group": "Content",
                    "name": "Text",
                    "value": "<p>Built to adapt to changing needs.</p>",
                }
            ],
        },
        {
            "component_name": "Image",
            "name": "feature-3-image",
            "display_name": "Possibility Image",
            "description": "Image representing possibility.",
            "sort_order": 1100,
            "fields": [
                {"group": "Image", "name": "Image", "value": "MEDIA:teamwork.jpg"},
                {"group": "Image", "name": "Alt Text", "value": "Possibility"},
            ],
        },
        {
            "component_name": "Title",
            "name": "feature-3-title",
            "display_name": "Possibility Title",
            "description": "Title for the possibility feature.",
            "sort_order": 1200,
            "fields": [
                {"group": "Content", "name": "Text", "value": "Possibility"},
                {"group": "Content", "name": "Level", "value": "h3"},
            ],
        },
        {
            "component_name": "RichText",
            "name": "feature-3-description",
            "display_name": "Possibility Description",
            "description": "Description for the possibility feature.",
            "sort_order": 1300,
            "fields": [
                {
                    "group": "Content",
                    "name": "Text",
                    "value": "<p>Room to grow and explore.</p>",
                }
            ],
        },
    ]


@dataclass(frozen=True)
class PlacementDefinition:
    component_name: str
    datasource_name: str
    placeholder_key: str
    children: tuple["PlacementDefinition", ...] = field(default_factory=tuple)


def placement_definitions() -> tuple[PlacementDefinition, ...]:
    return (
        PlacementDefinition(
            component_name="BackgroundContainer",
            datasource_name="hero-background",
            placeholder_key="headless-main",
            children=(
                PlacementDefinition(
                    component_name="Title",
                    datasource_name="hero-title",
                    placeholder_key="background-container",
                ),
                PlacementDefinition(
                    component_name="RichText",
                    datasource_name="hero-description",
                    placeholder_key="background-container",
                ),
            ),
        ),
        PlacementDefinition(
            component_name="MediaText",
            datasource_name="introduction",
            placeholder_key="headless-main",
        ),
        PlacementDefinition(
            component_name="ColumnControl",
            datasource_name="features",
            placeholder_key="headless-main",
            children=tuple(
                child
                for index in range(1, 4)
                for child in (
                    PlacementDefinition(
                        "Image",
                        f"feature-{index}-image",
                        f"column-control-{index}",
                    ),
                    PlacementDefinition(
                        "Title",
                        f"feature-{index}-title",
                        f"column-control-{index}",
                    ),
                    PlacementDefinition(
                        "RichText",
                        f"feature-{index}-description",
                        f"column-control-{index}",
                    ),
                )
            ),
        ),
    )
