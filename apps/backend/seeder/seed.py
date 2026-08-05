"""Idempotent seeder for Sitecore-like content.

Usage:
    python -m apps.backend.seeder.seed

This script uses the project's AsyncSessionLocal factory so it will run against the same DB as the app.
"""
import sys
import asyncio
from typing import Optional

from sqlalchemy import select

from app.db.database import AsyncSessionLocal
from app.features.templates.models import (
    FieldType,
    Template,
    TemplateField,
    TemplateBaseTemplates,
)
from app.features.items.models import Item, ItemField

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

async def get_field_type(session, name: str) -> Optional[FieldType]:
    result = await session.execute(select(FieldType).where(FieldType.name == name))
    return result.scalars().first()


async def ensure_field_types(session):
    names = [
        "Single-Line Text",
        "Multi-Line Text",
        "Rich Text",
        "Checkbox",
        "Number",
        "Date",
        "Image",
        "Link",
        "Droplink",
        "Multilist",
    ]
    created = []
    for n in names:
        ft = await get_field_type(session, n)
        if not ft:
            ft = FieldType(name=n)
            session.add(ft)
            await session.flush()
            print(f"Created FieldType: {n}")
            created.append(ft)
        else:
            print(f"FieldType exists: {n}")
    return created


async def get_template_by_name(session, name: str) -> Optional[Template]:
    result = await session.execute(select(Template).where(Template.name == name))
    return result.scalars().first()


async def ensure_template(session, name: str, display_name: Optional[str] = None, description: Optional[str] = None) -> Template:
    t = await get_template_by_name(session, name)
    if not t:
        t = Template(name=name, display_name=display_name or name, description=description)
        session.add(t)
        await session.flush()
        print(f"Created Template: {name}")
    else:
        # ensure display_name/description are up to date
        changed = False
        if display_name and t.display_name != display_name:
            t.display_name = display_name
            changed = True
        if description and t.description != description:
            t.description = description
            changed = True
        if changed:
            session.add(t)
            await session.flush()
            print(f"Updated Template metadata: {name}")
        else:
            print(f"Template exists: {name}")
    return t


async def ensure_template_field(
    session,
    template: Template,
    field_type_name: str,
    name: str,
    display_name: Optional[str] = None,
    sort_order: int = 0,
    default_value: Optional[str] = None,
    source: Optional[str] = None,
    is_required: bool = False,
):
    # find ft
    ft = await get_field_type(session, field_type_name)
    if not ft:
        raise RuntimeError(f"FieldType not found: {field_type_name}")

    # check existing template field by template_id + name
    result = await session.execute(
        select(TemplateField).where(TemplateField.template_id == template.id, TemplateField.name == name)
    )
    tf = result.scalars().first()
    if not tf:
        tf = TemplateField(
            template_id=template.id,
            field_type_id=ft.id,
            name=name,
            display_name=display_name or name,
            sort_order=sort_order,
            default_value=default_value,
            source=source,
            is_required=is_required,
        )
        session.add(tf)
        await session.flush()
        print(f"Created TemplateField: {template.name}/{name}")
    else:
        changed = False
        if tf.display_name != (display_name or name):
            tf.display_name = display_name or name
            changed = True
        if tf.default_value != default_value:
            tf.default_value = default_value
            changed = True
        if tf.sort_order != sort_order:
            tf.sort_order = sort_order
            changed = True
        if changed:
            session.add(tf)
            await session.flush()
            print(f"Updated TemplateField: {template.name}/{name}")
        else:
            print(f"TemplateField exists: {template.name}/{name}")
    return tf


async def ensure_base_template(session, template: Template, base_template: Template):
    # Check association exists
    result = await session.execute(
        select(TemplateBaseTemplates).where(
            TemplateBaseTemplates.template_id == template.id,
            TemplateBaseTemplates.base_template_id == base_template.id,
        )
    )
    assoc = result.scalars().first()
    if not assoc:
        assoc = TemplateBaseTemplates()
        assoc.template_id = template.id
        assoc.base_template_id = base_template.id
        session.add(assoc)
        await session.flush()
        print(f"Attached base template: {template.name} -> {base_template.name}")
    else:
        print(f"Base template already attached: {template.name} -> {base_template.name}")


async def get_item_by_path(session, path: str) -> Optional[Item]:
    result = await session.execute(select(Item).where(Item.path == path))
    return result.scalars().first()


async def ensure_item(session, name: str, display_name: str, template: Template, parent: Optional[Item] = None, sort_order: int = 0, description: Optional[str] = None) -> Item:
    if parent:
        path = f"{parent.path}/{name}"
        parent_id = parent.id
    else:
        path = f"/{name}"
        parent_id = None

    it = await get_item_by_path(session, path)
    if not it:
        it = Item(
            name=name,
            display_name=display_name,
            description=description,
            path=path,
            sort_order=sort_order,
            template_id=template.id,
            parent_id=parent_id,
        )
        session.add(it)
        await session.flush()
        print(f"Created Item: {path} (template={template.name})")
    else:
        changed = False
        if it.display_name != display_name:
            it.display_name = display_name
            changed = True
        if it.template_id != template.id:
            it.template_id = template.id
            changed = True
        if it.sort_order != sort_order:
            it.sort_order = sort_order
            changed = True
        if changed:
            session.add(it)
            await session.flush()
            print(f"Updated Item: {path}")
        else:
            print(f"Item exists: {path}")
    return it


async def set_item_field(session, item: Item, template_field_name: str, value: Optional[str]):
    # find template field for the item's template or its base templates
    result = await session.execute(select(TemplateField).where(TemplateField.template_id == item.template_id, TemplateField.name == template_field_name))
    tf = result.scalars().first()
    if not tf:
        # try to find field on base templates by simple search (fields with same name across templates)
        result = await session.execute(select(TemplateField).where(TemplateField.name == template_field_name))
        tf = result.scalars().first()
    if not tf:
        raise RuntimeError(f"TemplateField not found: {template_field_name} for item {item.path}")

    # find existing item field
    result = await session.execute(
        select(ItemField).where(ItemField.item_id == item.id, ItemField.template_field_id == tf.id)
    )
    ifield = result.scalars().first()
    if not ifield:
        ifield = ItemField(item_id=item.id, template_field_id=tf.id, value=value)
        session.add(ifield)
        await session.flush()
        print(f"Created ItemField: {item.path} / {template_field_name} = {value}")
    else:
        if ifield.value != value:
            ifield.value = value
            session.add(ifield)
            await session.flush()
            print(f"Updated ItemField: {item.path} / {template_field_name} = {value}")
        else:
            print(f"ItemField up-to-date: {item.path} / {template_field_name}")


async def seed():
    async with AsyncSessionLocal() as session:
        # Field types
        await ensure_field_types(session)

        # Templates
        t_standard = await ensure_template(session, "Standard Template", "Standard Template")
        t_content = await ensure_template(session, "Content Page", "Content Page")
        t_home = await ensure_template(session, "Home", "Home")
        t_article = await ensure_template(session, "Article", "Article")
        t_product = await ensure_template(session, "Product", "Product")
        t_category = await ensure_template(session, "Category", "Category")
        t_author = await ensure_template(session, "Author", "Author")

        # Attach base templates
        await ensure_base_template(session, t_content, t_standard)
        await ensure_base_template(session, t_home, t_content)
        await ensure_base_template(session, t_article, t_content)
        await ensure_base_template(session, t_product, t_content)
        await ensure_base_template(session, t_author, t_content)

        # Template Fields
        # Standard Template: Title, Navigation Title, Workflow
        await ensure_template_field(session, t_standard, "Single-Line Text", "Title", "Title", sort_order=10)
        await ensure_template_field(session, t_standard, "Single-Line Text", "Navigation Title", "Navigation Title", sort_order=20)
        await ensure_template_field(session, t_standard, "Single-Line Text", "Workflow", "Workflow", sort_order=30)

        # Content Page: SEO Title, SEO Description, Hide From Navigation
        await ensure_template_field(session, t_content, "Single-Line Text", "SEO Title", "SEO Title", sort_order=10)
        await ensure_template_field(session, t_content, "Multi-Line Text", "SEO Description", "SEO Description", sort_order=20)
        await ensure_template_field(session, t_content, "Checkbox", "Hide From Navigation", "Hide From Navigation", sort_order=30)

        # Article: Body, Author, Publish Date, Thumbnail
        await ensure_template_field(session, t_article, "Rich Text", "Body", "Body", sort_order=10)
        await ensure_template_field(session, t_article, "Droplink", "Author", "Author", sort_order=20)
        await ensure_template_field(session, t_article, "Date", "Publish Date", "Publish Date", sort_order=30)
        await ensure_template_field(session, t_article, "Image", "Thumbnail", "Thumbnail", sort_order=40)

        # Product: Price, SKU, Gallery
        await ensure_template_field(session, t_product, "Number", "Price", "Price", sort_order=10)
        await ensure_template_field(session, t_product, "Single-Line Text", "SKU", "SKU", sort_order=20)
        await ensure_template_field(session, t_product, "Multilist", "Gallery", "Gallery", sort_order=30)

        # Create content tree
        home = await ensure_item(session, "home", "Home", t_home)

        about = await ensure_item(session, "about", "About", t_content, parent=home)

        # Authors
        authors_folder = await ensure_item(session, "authors", "Authors", t_content, parent=home)
        author_john = await ensure_item(session, "john-doe", "John Doe", t_author, parent=authors_folder)
        author_jane = await ensure_item(session, "jane-doe", "Jane Doe", t_author, parent=authors_folder)

        # Blog and articles
        blog = await ensure_item(session, "blog", "Blog", t_content, parent=home)
        a1 = await ensure_item(session, "first-article", "First Article", t_article, parent=blog)
        a2 = await ensure_item(session, "second-article", "Second Article", t_article, parent=blog)
        a3 = await ensure_item(session, "third-article", "Third Article", t_article, parent=blog)

        # Products and items
        products = await ensure_item(session, "products", "Products", t_content, parent=home)
        p1 = await ensure_item(session, "laptop", "Laptop", t_product, parent=products)
        p2 = await ensure_item(session, "keyboard", "Keyboard", t_product, parent=products)
        p3 = await ensure_item(session, "mouse", "Mouse", t_product, parent=products)

        # Update some item fields (Title, Body, Author, Price, SKU, Thumbnail)
        await set_item_field(session, home, "Title", "Welcome to our site")
        await set_item_field(session, about, "Title", "About Us")

        await set_item_field(session, a1, "Title", "Hello World")
        await set_item_field(session, a1, "Body", "<p>This is the first article body.</p>")
        # link to John Doe by id (Droplink stores an id as string)
        await set_item_field(session, a1, "Author", str(author_john.id))
        await set_item_field(session, a1, "Publish Date", "2026-08-01T09:00:00")
        await set_item_field(session, a1, "Thumbnail", "https://example.com/thumbs/first.jpg")

        await set_item_field(session, p1, "Title", "Ultra Laptop")
        await set_item_field(session, p1, "Price", "1299.99")
        await set_item_field(session, p1, "SKU", "LAP-001")
        await set_item_field(session, p1, "Gallery", "https://example.com/products/laptop/1.jpg;https://example.com/products/laptop/2.jpg")

        await set_item_field(session, author_john, "Title", "John Doe")
        await set_item_field(session, author_jane, "Title", "Jane Doe")

        # commit at end
        await session.commit()
        print("Seeding complete.")


def main():
    asyncio.run(seed())


if __name__ == "__main__":
    main()
