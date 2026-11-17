from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


def normalize_seed_name(value: str) -> str:
    normalized = value.strip().lower().replace(" ", "-")
    return "-".join(part for part in normalized.split("-") if part)


@dataclass
class SeedNodeSpec:
    name: str
    kind: str = "folder"
    display_name: str | None = None
    description: str | None = None
    sort_order: int = 0
    children: list["SeedNodeSpec"] = field(default_factory=list)
    template_name: str | None = None
    component_name: str | None = None
    placeholder_key: str | None = None

    @property
    def label(self) -> str:
        return self.display_name or self.name


def build_seed_config(project_name: str) -> list[SeedNodeSpec]:
    project_name = normalize_seed_name(project_name)
    return [
        SeedNodeSpec(
            name="content",
            kind="folder",
            children=[
                SeedNodeSpec(
                    name=project_name,
                    kind="folder",
                    display_name=project_name,
                    children=[
                        SeedNodeSpec(
                            name="website",
                            kind="site",
                            display_name="Website",
                            children=[
                                SeedNodeSpec(
                                    name="home",
                                    kind="folder",
                                    display_name="Home",
                                    children=[
                                        SeedNodeSpec(
                                            name="home",
                                            kind="item",
                                            display_name="Home",
                                            template_name="home",
                                        ),
                                        SeedNodeSpec(
                                            name="about",
                                            kind="item",
                                            display_name="About",
                                            template_name="page",
                                        ),
                                        SeedNodeSpec(
                                            name="contact",
                                            kind="item",
                                            display_name="Contact",
                                            template_name="page",
                                        ),
                                        SeedNodeSpec(
                                            name="blog",
                                            kind="folder",
                                            display_name="Blog",
                                            children=[
                                                SeedNodeSpec(
                                                    name="first-article",
                                                    kind="item",
                                                    display_name="First Article",
                                                    template_name="article",
                                                )
                                            ],
                                        ),
                                    ],
                                ),
                                SeedNodeSpec(
                                    name="media",
                                    kind="folder",
                                    display_name="Media",
                                    children=[
                                        SeedNodeSpec(
                                            name="images",
                                            kind="folder",
                                            display_name="Images",
                                        ),
                                        SeedNodeSpec(
                                            name="documents",
                                            kind="folder",
                                            display_name="Documents",
                                        ),
                                    ],
                                ),
                                SeedNodeSpec(
                                    name="data",
                                    kind="folder",
                                    display_name="Data",
                                    children=[
                                        SeedNodeSpec(
                                            name="authors",
                                            kind="folder",
                                            display_name="Authors",
                                            children=[
                                                SeedNodeSpec(
                                                    name="john-doe",
                                                    kind="item",
                                                    display_name="John Doe",
                                                    template_name="author",
                                                )
                                            ],
                                        ),
                                        SeedNodeSpec(
                                            name="shared-components",
                                            kind="folder",
                                            display_name="Shared Components",
                                        ),
                                    ],
                                ),
                                SeedNodeSpec(
                                    name="dictionary",
                                    kind="folder",
                                    display_name="Dictionary",
                                ),
                                SeedNodeSpec(
                                    name="presentation",
                                    kind="folder",
                                    display_name="Presentation",
                                    children=[
                                        SeedNodeSpec(
                                            name="details",
                                            kind="folder",
                                            display_name="Details",
                                        ),
                                        SeedNodeSpec(
                                            name="headless",
                                            kind="folder",
                                            display_name="Headless",
                                        ),
                                    ],
                                ),
                                SeedNodeSpec(
                                    name="settings",
                                    kind="folder",
                                    display_name="Settings",
                                    children=[
                                        SeedNodeSpec(
                                            name="site-grouping",
                                            kind="folder",
                                            display_name="Site Grouping",
                                        ),
                                        SeedNodeSpec(
                                            name="site-settings",
                                            kind="folder",
                                            display_name="Site Settings",
                                        ),
                                    ],
                                ),
                            ],
                        )
                    ],
                )
            ],
        ),
        SeedNodeSpec(
            name="templates",
            kind="folder",
            display_name="Templates",
            children=[
                SeedNodeSpec(
                    name="system",
                    kind="folder",
                    display_name="System",
                    children=[
                        SeedNodeSpec(
                            name="standard-template",
                            kind="template",
                            display_name="Standard Template",
                        ),
                        SeedNodeSpec(name="page", kind="template", display_name="Page"),
                    ],
                ),
                SeedNodeSpec(
                    name="feature",
                    kind="folder",
                    display_name="Feature",
                    children=[
                        SeedNodeSpec(
                            name="image",
                            kind="folder",
                            display_name="Image",
                            children=[
                                SeedNodeSpec(
                                    name="image",
                                    kind="template",
                                    display_name="Image",
                                )
                            ],
                        ),
                        SeedNodeSpec(
                            name="title",
                            kind="folder",
                            display_name="Title",
                            children=[
                                SeedNodeSpec(
                                    name="title",
                                    kind="template",
                                    display_name="Title",
                                )
                            ],
                        ),
                        SeedNodeSpec(
                            name="rich-text",
                            kind="folder",
                            display_name="Rich Text",
                            children=[
                                SeedNodeSpec(
                                    name="rich-text",
                                    kind="template",
                                    display_name="Rich Text",
                                )
                            ],
                        ),
                        SeedNodeSpec(
                            name="background-container",
                            kind="folder",
                            display_name="Background Container",
                            children=[
                                SeedNodeSpec(
                                    name="background-container",
                                    kind="template",
                                    display_name="Background Container",
                                )
                            ],
                        ),
                        SeedNodeSpec(
                            name="media-text",
                            kind="folder",
                            display_name="Media Text",
                            children=[
                                SeedNodeSpec(
                                    name="media-text",
                                    kind="template",
                                    display_name="Media Text",
                                )
                            ],
                        ),
                        SeedNodeSpec(
                            name="column-control",
                            kind="folder",
                            display_name="Column Control",
                            children=[
                                SeedNodeSpec(
                                    name="column-control",
                                    kind="template",
                                    display_name="Column Control",
                                )
                            ],
                        ),
                    ],
                ),
                SeedNodeSpec(
                    name="features",
                    kind="folder",
                    display_name="Features",
                    children=[
                        SeedNodeSpec(
                            name=project_name,
                            kind="folder",
                            display_name=project_name,
                            children=[
                                SeedNodeSpec(name="home", kind="template", display_name="Home"),
                                SeedNodeSpec(name="page", kind="template", display_name="Page"),
                                SeedNodeSpec(
                                    name="article",
                                    kind="template",
                                    display_name="Article",
                                ),
                                SeedNodeSpec(
                                    name="author",
                                    kind="template",
                                    display_name="Author",
                                ),
                            ],
                        )
                    ],
                ),
            ],
        ),
        SeedNodeSpec(
            name="layout",
            kind="folder",
            display_name="Layout",
            children=[
                SeedNodeSpec(
                    name="layouts",
                    kind="folder",
                    display_name="Layouts",
                    children=[
                        SeedNodeSpec(
                            name="system",
                            kind="folder",
                            display_name="System",
                            children=[
                                SeedNodeSpec(
                                    name="default-layout",
                                    kind="layout",
                                    display_name="Default Layout",
                                )
                            ],
                        ),
                        SeedNodeSpec(
                            name="project",
                            kind="folder",
                            display_name="Project",
                            children=[
                                SeedNodeSpec(
                                    name=project_name,
                                    kind="folder",
                                    display_name=project_name,
                                )
                            ],
                        ),
                    ],
                ),
                SeedNodeSpec(
                    name="renderings",
                    kind="folder",
                    display_name="Renderings",
                    children=[
                        SeedNodeSpec(
                            name="system",
                            kind="folder",
                            display_name="System",
                            children=[
                                SeedNodeSpec(
                                    name="image",
                                    kind="rendering",
                                    display_name="Image",
                                ),
                                SeedNodeSpec(
                                    name="title",
                                    kind="rendering",
                                    display_name="Title",
                                ),
                                SeedNodeSpec(
                                    name="rich-text",
                                    kind="rendering",
                                    display_name="Rich Text",
                                ),
                                SeedNodeSpec(
                                    name="background-container",
                                    kind="rendering",
                                    display_name="Background Container",
                                ),
                                SeedNodeSpec(
                                    name="media-text",
                                    kind="rendering",
                                    display_name="Media Text",
                                ),
                                SeedNodeSpec(
                                    name="column-control",
                                    kind="rendering",
                                    display_name="Column Control",
                                ),
                            ],
                        ),
                        SeedNodeSpec(
                            name="project",
                            kind="folder",
                            display_name="Project",
                            children=[
                                SeedNodeSpec(
                                    name=project_name,
                                    kind="folder",
                                    display_name=project_name,
                                )
                            ],
                        ),
                    ],
                ),
                SeedNodeSpec(
                    name="placeholders",
                    kind="folder",
                    display_name="Placeholders",
                    children=[
                        SeedNodeSpec(
                            name="system",
                            kind="folder",
                            display_name="System",
                            children=[
                                SeedNodeSpec(
                                    name="headless-header",
                                    kind="placeholder",
                                    display_name="headless-header",
                                ),
                                SeedNodeSpec(
                                    name="headless-main",
                                    kind="placeholder",
                                    display_name="headless-main",
                                ),
                                SeedNodeSpec(
                                    name="headless-footer",
                                    kind="placeholder",
                                    display_name="headless-footer",
                                ),
                            ],
                        ),
                        SeedNodeSpec(
                            name="feature",
                            kind="folder",
                            display_name="Feature",
                            children=[
                                SeedNodeSpec(
                                    name="background-container",
                                    kind="placeholder",
                                    display_name="background-container",
                                ),
                                SeedNodeSpec(
                                    name="column-control",
                                    kind="placeholder",
                                    display_name="column-control",
                                ),
                            ],
                        ),
                        SeedNodeSpec(
                            name="project",
                            kind="folder",
                            display_name="Project",
                            children=[
                                SeedNodeSpec(
                                    name=project_name,
                                    kind="folder",
                                    display_name=project_name,
                                )
                            ],
                        ),
                    ],
                ),
            ],
        ),
        SeedNodeSpec(
            name="media-library",
            kind="folder",
            display_name="Media Library",
            children=[
                SeedNodeSpec(
                    name="project",
                    kind="folder",
                    display_name="Project",
                    children=[
                        SeedNodeSpec(
                            name=project_name,
                            kind="folder",
                            display_name=project_name,
                            children=[
                                SeedNodeSpec(name="images", kind="folder", display_name="Images"),
                                SeedNodeSpec(
                                    name="documents",
                                    kind="folder",
                                    display_name="Documents",
                                ),
                            ],
                        )
                    ],
                )
            ],
        ),
        SeedNodeSpec(
            name="system",
            kind="folder",
            display_name="System",
            children=[
                SeedNodeSpec(
                    name="settings",
                    kind="folder",
                    display_name="Settings",
                    children=[
                        SeedNodeSpec(
                            name="project",
                            kind="folder",
                            display_name="Project",
                            children=[
                                SeedNodeSpec(
                                    name=project_name,
                                    kind="folder",
                                    display_name=project_name,
                                    children=[
                                        SeedNodeSpec(
                                            name="modules",
                                            kind="folder",
                                            display_name="Modules",
                                        )
                                    ],
                                )
                            ],
                        )
                    ],
                )
            ],
        ),
    ]


def default_field_types() -> list[dict[str, Any]]:
    return [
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
