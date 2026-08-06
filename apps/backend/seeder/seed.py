"""Idempotent seeder for Sitecore-like content.

Usage:
    python -m apps.backend.seeder.seed

This script uses the project's AsyncSessionLocal factory so it will run against the same DB as the app.
"""
import sys
import asyncio
from typing import Any, Optional

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from app.core.field_types import StorageType
from app.db.database import AsyncSessionLocal
from app.features.templates.models import (
    FieldType,
    Template,
    TemplateField,
    TemplateBaseTemplates,
)
from app.features.items.models import Item, ItemField
from app.graphql.services import ServiceFactory
from app.features.templates.graphql import (
    FieldTypeInput,
    TemplateFieldInput,
    TemplateInput,
    TemplateType,
)
from app.features.items.graphql import ItemInput, ItemFieldInput, ItemType

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

FIELD_TYPES = [
    {
        "name": "single_line_text",
        "display_name": "Single-Line Text",
        "description": "A single line of text.",
        "storage_type": StorageType.STRING,
    },
    {
        "name": "multi_line_text",
        "display_name": "Multi-Line Text",
        "description": "Multiple lines of text.",
        "storage_type": StorageType.STRING,
    },
    {
        "name": "rich_text",
        "display_name": "Rich Text",
        "description": "Rich text with HTML content.",
        "storage_type": StorageType.STRING,
    },
    {
        "name": "checkbox",
        "display_name": "Checkbox",
        "description": "A boolean checkbox field.",
        "storage_type": StorageType.BOOLEAN,
    },
    {
        "name": "integer",
        "display_name": "Integer",
        "description": "An integer field.",
        "storage_type": StorageType.INTEGER,
    },
    {
        "name": "number",
        "display_name": "Number",
        "description": "A floating point number.",
        "storage_type": StorageType.FLOAT,
    },
    {
        "name": "date",
        "display_name": "Date",
        "description": "A date field.",
        "storage_type": StorageType.DATETIME,
    },
    {
        "name": "datetime",
        "display_name": "DateTime",
        "description": "A datetime field.",
        "storage_type": StorageType.DATETIME,
    },
    {
        "name": "image",
        "display_name": "Image",
        "description": "An image field.",
        "storage_type": StorageType.JSON,
    },
    {
        "name": "general_link",
        "display_name": "General Link",
        "description": "A general link field.",
        "storage_type": StorageType.JSON,
    },
    {
        "name": "file",
        "display_name": "File",
        "description": "A file upload field.",
        "storage_type": StorageType.JSON,
    },
    {
        "name": "droplink",
        "display_name": "Droplink",
        "description": "A droplink to another item.",
        "storage_type": StorageType.UUID,
    },
    {
        "name": "droptree",
        "display_name": "Droptree",
        "description": "A droptree to another item.",
        "storage_type": StorageType.UUID,
    },
    {
        "name": "multilist",
        "display_name": "Multilist",
        "description": "A multilist of linked items.",
        "storage_type": StorageType.JSON,
    },
    {
        "name": "treelist",
        "display_name": "Treelist",
        "description": "A treelist of linked items.",
        "storage_type": StorageType.JSON,
    },
]


async def get_field_type(session, name: str) -> Optional[FieldType]:
    result = await session.execute(select(FieldType).where(FieldType.name == name))
    return result.scalars().first()


async def get_template_by_name(session, name: str) -> Optional[Template]:
    result = await session.execute(select(Template).where(Template.name == name))
    return result.scalars().first()


async def get_template_field(session, template_id, name: str) -> Optional[TemplateField]:
    result = await session.execute(
        select(TemplateField).where(TemplateField.template_id == template_id, TemplateField.name == name)
    )
    return result.scalars().first()


async def get_item_by_path(session, path: str) -> Optional[Item]:
    result = await session.execute(select(Item).where(Item.path == path))
    return result.scalars().first()


async def ensure_field_types(factory: ServiceFactory, session) -> list[FieldTypeInput]:
    created = []
    for field_type in FIELD_TYPES:
        existing = await get_field_type(session, field_type["name"])
        if existing:
            print(f"FieldType exists: {field_type['name']}")
            continue

        input_data = FieldTypeInput(
            name=field_type["name"],
            display_name=field_type["display_name"],
            description=field_type["description"],
            storage_type=field_type["storage_type"],
        )
        created_type = await factory.field_types.create(input_data)
        print(f"Created FieldType: {created_type.name}")
        created.append(created_type)

    return created


async def ensure_template(factory: ServiceFactory, session, name: str, display_name: str, description: Optional[str] = None) -> TemplateType:
    existing = await get_template_by_name(session, name)
    if existing:
        updated = await factory.templates.update(
            existing.id,
            TemplateInput(name=name, display_name=display_name, description=description),
        )
        if updated is None:
            raise RuntimeError(f"Failed to update template: {name}")
        print(f"Template exists: {name}")
        return updated

    created = await factory.templates.create(
        TemplateInput(name=name, display_name=display_name, description=description)
    )
    print(f"Created Template: {name}")
    return created


async def ensure_template_field(
    factory: ServiceFactory,
    session,
    template_id,
    field_type_name: str,
    name: str,
    display_name: str,
    sort_order: int = 0,
    default_value: Any = None,
    source: Optional[str] = None,
    is_required: bool = False,
) -> Any:
    existing = await get_template_field(session, template_id, name)
    field_type = await get_field_type(session, field_type_name)
    if not field_type:
        raise RuntimeError(f"FieldType not found: {field_type_name}")

    input_data = TemplateFieldInput(
        template_id=template_id,
        field_type_id=field_type.id,
        name=name,
        display_name=display_name,
        description=None,
        source=source,
        default_value=default_value,
        sort_order=sort_order,
        is_shared=False,
        is_unversioned=False,
        is_required=is_required,
        regex=None,
        min_length=None,
        max_length=None,
        min_value=None,
        max_value=None,
    )

    if existing:
        updated = await factory.template_fields.update(existing.id, input_data)
        if updated is None:
            raise RuntimeError(f"Failed to update template field: {name} on template {template_id}")
        print(f"TemplateField exists: {template_id}/{name}")
        return updated

    created = await factory.template_fields.create(input_data)
    print(f"Created TemplateField: {template_id}/{name}")
    return created


async def ensure_base_template(factory: ServiceFactory, session, template_id, base_template_id):
    result = await session.execute(
        select(TemplateBaseTemplates).where(
            TemplateBaseTemplates.template_id == template_id,
            TemplateBaseTemplates.base_template_id == base_template_id,
        )
    )
    existing = result.scalars().first()
    if existing:
        print(f"Base template already attached: {template_id} -> {base_template_id}")
        return

    success = await factory.templates.add_base_template(template_id, [base_template_id])
    if not success:
        raise RuntimeError(f"Unable to attach base template {base_template_id} to {template_id}")
    print(f"Attached base template: {template_id} -> {base_template_id}")


async def ensure_item(factory: ServiceFactory, session, name: str, display_name: str, template_id, parent_id=None, sort_order: int = 0, description: Optional[str] = None) -> ItemType:
    if parent_id:
        parent = await session.get(Item, parent_id)
        if not parent:
            raise RuntimeError(f"Parent item not found: {parent_id}")
        path = f"{parent.path}/{name}"
    else:
        path = f"/{name}"

    existing = await get_item_by_path(session, path)
    if existing:
        updated = await factory.items.update(
            existing.id,
            ItemInput(
                name=existing.name,
                display_name=display_name,
                description=description,
                sort_order=sort_order,
                template_id=template_id,
                parent_id=parent_id,
            ),
        )
        if updated is None:
            raise RuntimeError(f"Failed to update item: {path}")
        print(f"Item exists: {path}")
        return updated

    created = await factory.items.create(
        ItemInput(
            name=name,
            display_name=display_name,
            description=description,
            sort_order=sort_order,
            template_id=template_id,
            parent_id=parent_id,
        )
    )
    print(f"Created Item: {path} (template_id={template_id})")
    return created


async def set_item_field(factory: ServiceFactory, item_id, template_field_name: str, value: Any) -> None:
    fields = await factory.item_fields.get_by_item_id(item_id)
    item_field = next(
        (field for field in fields if field.template_field.name == template_field_name),
        None,
    )
    if not item_field:
        raise RuntimeError(f"Item field not found: {template_field_name} for item {item_id}")

    await factory.item_fields.update(
        item_field.id,
        ItemFieldInput(
            item_id=item_id,
            template_field_id=item_field.template_field_id,
            value=value,
        ),
    )
    print(f"Updated ItemField: {item_id} / {template_field_name} = {value}")


async def seed():
    async with AsyncSessionLocal() as session:
        factory = ServiceFactory(session)

        await ensure_field_types(factory, session)

        t_standard = await ensure_template(factory, session, "standard_template", "Standard Template")
        t_content = await ensure_template(factory, session, "content_page", "Content Page")
        t_home = await ensure_template(factory, session, "home", "Home")
        t_article = await ensure_template(factory, session, "article", "Article")
        t_product = await ensure_template(factory, session, "product", "Product")
        t_category = await ensure_template(factory, session, "category", "Category")
        t_author = await ensure_template(factory, session, "author", "Author")

        await ensure_base_template(factory, session, t_content.id, t_standard.id)
        await ensure_base_template(factory, session, t_home.id, t_content.id)
        await ensure_base_template(factory, session, t_article.id, t_content.id)
        await ensure_base_template(factory, session, t_product.id, t_content.id)
        await ensure_base_template(factory, session, t_author.id, t_content.id)

        await ensure_template_field(
            factory,
            session,
            t_standard.id,
            "single_line_text",
            "title",
            "Title",
            sort_order=10,
        )
        await ensure_template_field(
            factory,
            session,
            t_standard.id,
            "single_line_text",
            "navigation_title",
            "Navigation Title",
            sort_order=20,
        )
        await ensure_template_field(
            factory,
            session,
            t_standard.id,
            "single_line_text",
            "workflow",
            "Workflow",
            sort_order=30,
        )

        await ensure_template_field(
            factory,
            session,
            t_content.id,
            "single_line_text",
            "seo_title",
            "SEO Title",
            sort_order=10,
        )
        await ensure_template_field(
            factory,
            session,
            t_content.id,
            "multi_line_text",
            "seo_description",
            "SEO Description",
            sort_order=20,
        )
        await ensure_template_field(
            factory,
            session,
            t_content.id,
            "checkbox",
            "hide_from_navigation",
            "Hide From Navigation",
            sort_order=30,
        )

        await ensure_template_field(
            factory,
            session,
            t_article.id,
            "rich_text",
            "body",
            "Body",
            sort_order=10,
        )
        await ensure_template_field(
            factory,
            session,
            t_article.id,
            "droplink",
            "author",
            "Author",
            sort_order=20,
        )
        await ensure_template_field(
            factory,
            session,
            t_article.id,
            "date",
            "publish_date",
            "Publish Date",
            sort_order=30,
        )
        await ensure_template_field(
            factory,
            session,
            t_article.id,
            "image",
            "thumbnail",
            "Thumbnail",
            sort_order=40,
        )

        await ensure_template_field(
            factory,
            session,
            t_product.id,
            "number",
            "price",
            "Price",
            sort_order=10,
        )
        await ensure_template_field(
            factory,
            session,
            t_product.id,
            "single_line_text",
            "sku",
            "SKU",
            sort_order=20,
        )
        await ensure_template_field(
            factory,
            session,
            t_product.id,
            "multilist",
            "gallery",
            "Gallery",
            sort_order=30,
        )

        home = await ensure_item(factory, session, "home", "Home", t_home.id)
        about = await ensure_item(factory, session, "about", "About", t_content.id, parent_id=home.id)

        authors_folder = await ensure_item(factory, session, "authors", "Authors", t_content.id, parent_id=home.id)
        author_john = await ensure_item(factory, session, "john-doe", "John Doe", t_author.id, parent_id=authors_folder.id)
        author_jane = await ensure_item(factory, session, "jane-doe", "Jane Doe", t_author.id, parent_id=authors_folder.id)

        blog = await ensure_item(factory, session, "blog", "Blog", t_content.id, parent_id=home.id)
        a1 = await ensure_item(factory, session, "first-article", "First Article", t_article.id, parent_id=blog.id)
        a2 = await ensure_item(factory, session, "second-article", "Second Article", t_article.id, parent_id=blog.id)
        a3 = await ensure_item(factory, session, "third-article", "Third Article", t_article.id, parent_id=blog.id)

        products = await ensure_item(factory, session, "products", "Products", t_content.id, parent_id=home.id)
        p1 = await ensure_item(factory, session, "laptop", "Laptop", t_product.id, parent_id=products.id)
        p2 = await ensure_item(factory, session, "keyboard", "Keyboard", t_product.id, parent_id=products.id)
        p3 = await ensure_item(factory, session, "mouse", "Mouse", t_product.id, parent_id=products.id)

        await set_item_field(factory, home.id, "title", "Welcome to our site")
        await set_item_field(factory, about.id, "title", "About Us")

        await set_item_field(factory, a1.id, "title", "Hello World")
        await set_item_field(factory, a1.id, "body", "<p>This is the first article body.</p>")
        await set_item_field(factory, a1.id, "author", str(author_john.id))
        await set_item_field(factory, a1.id, "publish_date", "2026-08-01")
        await set_item_field(factory, a1.id, "thumbnail", {
            "image_url" : "https://fastly.picsum.photos/id/290/300/200.jpg?hmac=6wTaiPU-UNW8ZmnxHgmvWbYgKDagHVBX4zGoQLKf3ZE",
            "image_base64" : None,
            "alt": "landscape image",
            "width" : None,
            "height" : None,
            "ratio" : 1.5,
        })

        await set_item_field(factory, p1.id, "title", "Ultra Laptop")
        await set_item_field(factory, p1.id, "price", 1299.99)
        await set_item_field(factory, p1.id, "sku", "LAP-001")
        await set_item_field(factory, p1.id, "gallery", [])

        await set_item_field(factory, author_john.id, "title", "John Doe")
        await set_item_field(factory, author_jane.id, "title", "Jane Doe")

        try:
            await session.commit()
        except IntegrityError as exc:
            await session.rollback()
            raise

        print("Seeding complete.")


def main():
    asyncio.run(seed())


if __name__ == "__main__":
    main()
