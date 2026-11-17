"""Project-driven backend seeder.

Run from apps/backend with either:
    python -m seeder
"""

from __future__ import annotations

import argparse
import asyncio
import posixpath
import sys
from typing import Any

from rich.progress import BarColumn, Progress, TaskProgressColumn, TextColumn
from sqlalchemy import MetaData, select, text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.core import validate_node_name
from app.core.exceptions import NotFoundError
from app.core.field_types.base import NodeType, StorageType
from app.db.database import AsyncSessionLocal, EdgeAsyncSessionLocal
from app.db.edge_models import EdgeBase
from app.db.models import Base
from app.features.field_types.graphql import CreateFieldTypeInput
from app.features.field_types.models import FieldType
from app.features.items.graphql import ItemInput
from app.features.language.graphql import CreateLanguageInput, CreateLocaleInput, LocaleType
from app.features.language.models import Language, Locale
from app.features.nodes.graphql import CreateNodeInput
from app.features.nodes.models import Node
from app.features.site.graphql import CreateSiteInput
from app.graphql.services import ServiceFactory

try:
    from .cli import prompt_mode, prompt_project_name
    from .config import build_seed_config, default_field_types, normalize_seed_name
except ImportError:  # pragma: no cover - supports direct module execution
    from seeder.cli import prompt_mode, prompt_project_name
    from seeder.config import build_seed_config, default_field_types, normalize_seed_name

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

NODE_KIND_TO_TYPE = {
    "folder": NodeType.FOLDER,
    "item": NodeType.ITEM,
    "template": NodeType.TEMPLATE,
    "site": NodeType.SITE,
    "layout": NodeType.LAYOUT,
    "rendering": NodeType.RENDERING,
    "placeholder": NodeType.PLACEHOLDER,
}

STORAGE_TYPE_BY_NAME = {
    "string": StorageType.STRING,
    "boolean": StorageType.BOOLEAN,
    "integer": StorageType.INTEGER,
    "float": StorageType.FLOAT,
    "datetime": StorageType.DATETIME,
    "json": StorageType.JSON,
    "uuid": StorageType.UUID,
}


def _node_id(entity: Any) -> Any:
    if entity is None:
        raise ValueError("Cannot resolve node id from null entity.")
    if hasattr(entity, "node_id"):
        return entity.node_id
    if hasattr(entity, "node") and entity.node is not None:
        return entity.node.id
    if hasattr(entity, "id"):
        return entity.id
    raise TypeError(f"Unsupported seeder entity: {type(entity)!r}")


async def get_or_create_default_locale(session, services: ServiceFactory) -> LocaleType:
    locale = (await session.execute(select(Locale).where(Locale.code == "en-us"))).scalars().first()
    if locale is not None:
        return locale

    language = (
        (await session.execute(select(Language).where(Language.code == "en"))).scalars().first()
    )
    if language is None:
        language = await services.language.create(
            CreateLanguageInput(name="English", native_name="English", code="en")
        )
        await session.commit()

    locale = await services.locale.create(
        CreateLocaleInput(language_id=language.id, code="en-us", name="English (US)")
    )
    await session.commit()
    return locale


async def ensure_default_field_types(session, services: ServiceFactory) -> None:
    for field in default_field_types():
        existing = (
            (await session.execute(select(FieldType).where(FieldType.name == field["name"])))
            .scalars()
            .first()
        )
        if existing is not None:
            continue

        await services.field_types.create(
            CreateFieldTypeInput(
                name=field["name"],
                display_name=field["display_name"],
                description=field["description"],
                storage_type=STORAGE_TYPE_BY_NAME[field["storage_type"]],
            )
        )

    await session.commit()


def build_truncate_statement(metadata: MetaData, session: AsyncSession) -> str | None:
    identifier_preparer = session.get_bind().dialect.identifier_preparer
    table_names = [
        identifier_preparer.format_table(table)
        for table in metadata.tables.values()
        if table.name != "alembic_version"
    ]
    if not table_names:
        return None
    return f"TRUNCATE TABLE {', '.join(table_names)} RESTART IDENTITY CASCADE"


async def clear_database(
    session_factory: async_sessionmaker[AsyncSession],
    metadata: MetaData,
) -> None:
    async with session_factory() as session:
        statement = build_truncate_statement(metadata, session)
        if statement is not None:
            await session.execute(text(statement))
            await session.commit()


async def ensure_spec_tree(
    services: ServiceFactory,
    spec_list: list[Any],
    parent_id: Any | None,
    parent_path: str,
    root_path: str,
    project_name: str,
    default_locale_id: Any,
    template_paths: set[str] | None = None,
) -> None:
    if template_paths is None:
        template_paths = set()

    for spec in spec_list:
        path = posixpath.join(parent_path, spec.name) if parent_path != "/" else "/" + spec.name
        kind = spec.kind.lower()
        node_parent_id = parent_id

        if kind == "folder":
            existing = await services.nodes.node_repository.get_by_path(path)
            if existing is None:
                created = await services.nodes.create(
                    CreateNodeInput(
                        name=spec.name,
                        display_name=spec.display_name or spec.name,
                        description=spec.description,
                        sort_order=spec.sort_order,
                        parent_id=node_parent_id,
                        node_type=NODE_KIND_TO_TYPE[kind],
                    )
                )
                node_parent_id = _node_id(created)
            else:
                node_parent_id = existing.node.id
        elif kind == "site":
            existing = await services.nodes.node_repository.get_by_path(path)
            if existing is None:
                site = await services.site.create(
                    CreateSiteInput(
                        node=CreateNodeInput(
                            name=spec.name,
                            display_name=spec.display_name or spec.name,
                            description=spec.description,
                            sort_order=spec.sort_order,
                            parent_id=node_parent_id,
                            node_type=NODE_KIND_TO_TYPE[kind],
                        ),
                        default_locale_id=default_locale_id,
                    )
                )
                node_parent_id = site.node_id
            else:
                node_parent_id = existing.node.id
        elif kind == "template":
            try:
                existing = await services.templates.get_by_path(path)
            except NotFoundError:
                existing = None
            if existing is None:
                created = await services.templates.create(
                    CreateNodeInput(
                        name=spec.name,
                        display_name=spec.display_name or spec.name,
                        description=spec.description,
                        sort_order=spec.sort_order,
                        parent_id=node_parent_id,
                        node_type=NODE_KIND_TO_TYPE[kind],
                    )
                )
                node_parent_id = created.node.id
                template_paths.add(path)
            else:
                node_parent_id = existing.node.id
                template_paths.add(path)
        elif kind in {"rendering", "placeholder", "layout"}:
            existing = await services.nodes.node_repository.get_by_path(path)
            if existing is not None:
                node_parent_id = existing.node.id
            elif kind == "placeholder":
                existing_placeholder = await services.placeholder.get_by_key(spec.name)
                if existing_placeholder is not None:
                    node_parent_id = existing_placeholder.node_id
                    print(
                        f"Reusing placeholder '{spec.name}' at '{existing_placeholder.node.path}'."
                    )
                else:
                    created = await services.nodes.create(
                        CreateNodeInput(
                            name=spec.name,
                            display_name=spec.display_name or spec.name,
                            description=spec.description,
                            sort_order=spec.sort_order,
                            parent_id=node_parent_id,
                            node_type=NODE_KIND_TO_TYPE[kind],
                        )
                    )
                    node_parent_id = _node_id(created)
            else:
                created = await services.nodes.create(
                    CreateNodeInput(
                        name=spec.name,
                        display_name=spec.display_name or spec.name,
                        description=spec.description,
                        sort_order=spec.sort_order,
                        parent_id=node_parent_id,
                        node_type=NODE_KIND_TO_TYPE[kind],
                    )
                )
                node_parent_id = _node_id(created)
        elif kind == "item":
            if not spec.template_name:
                raise ValueError(f"Seed item '{spec.name}' is missing a template reference.")
            template_path = posixpath.join(
                root_path, "templates", "features", project_name, spec.template_name
            )
            try:
                template = await services.templates.get_by_path(template_path)
                if template is None:
                    raise ValueError(f"Template not found for item seed: {template_path}")
            except NotFoundError as exc:
                raise ValueError(f"Template not found for item seed: {template_path}") from exc

            existing = await services.items.get_by_path(path)
            if existing is None:
                item = await services.items.create(
                    ItemInput(
                        node=CreateNodeInput(
                            name=spec.name,
                            display_name=spec.display_name or spec.name,
                            description=spec.description,
                            sort_order=spec.sort_order,
                            parent_id=node_parent_id,
                            node_type=NodeType.ITEM,
                        ),
                        template_id=template.id,
                    )
                )
                node_parent_id = item.node_id
            else:
                node_parent_id = existing.node_id
        else:
            raise ValueError(f"Unsupported seed node type: {kind!r}")

        if spec.children:
            await ensure_spec_tree(
                services,
                spec.children,
                node_parent_id,
                path,
                root_path,
                project_name,
                default_locale_id,
                template_paths,
            )


async def seed(mode: str, project_name: str) -> None:
    project_name = normalize_seed_name(project_name)
    validate_node_name(project_name)
    config = build_seed_config(project_name)
    branches = sorted(config, key=lambda spec: spec.name != "templates")

    with Progress(
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TaskProgressColumn(),
        transient=False,
    ) as progress:
        task_id = progress.add_task("Starting seeder", total=6 + len(branches))
        progress.refresh()

        if mode == "clean":
            await clear_database(AsyncSessionLocal, Base.metadata)
            progress.update(
                task_id,
                advance=1,
                description="Authoring database cleaned",
                refresh=True,
            )
            await clear_database(EdgeAsyncSessionLocal, EdgeBase.metadata)
            progress.update(
                task_id,
                advance=1,
                description="Edge database cleaned",
                refresh=True,
            )
        else:
            progress.update(
                task_id,
                advance=1,
                description="Patch mode: authoring data preserved",
                refresh=True,
            )
            progress.update(
                task_id,
                advance=1,
                description="Patch mode: edge data preserved",
                refresh=True,
            )

        async with AsyncSessionLocal() as session:
            services = ServiceFactory(session)
            root_result = await session.execute(select(Node).where(Node.parent_id.is_(None)))
            root_node = root_result.scalar_one_or_none()
            root_created = root_node is None and mode == "clean"
            if root_created:
                await services.nodes.create(
                    CreateNodeInput(
                        name="root",
                        display_name="Root",
                        parent_id=None,
                        node_type=NodeType.FOLDER,
                    )
                )
                root_result = await session.execute(select(Node).where(Node.parent_id.is_(None)))
                root_node = root_result.scalar_one_or_none()
            if root_node is None:
                raise ValueError("Cannot seed because the database has no root node.")
            progress.update(
                task_id,
                advance=1,
                description="Root node created" if root_created else "Root node verified",
                refresh=True,
            )

            await ensure_default_field_types(session, services)
            progress.update(
                task_id,
                advance=1,
                description="Field types created or verified",
                refresh=True,
            )
            locale = await get_or_create_default_locale(session, services)
            progress.update(
                task_id,
                advance=1,
                description="Default language and locale created or verified",
                refresh=True,
            )

            section_messages = {
                "templates": "Templates created or verified",
                "content": "Content, site, and items created or verified",
                "layout": "Layouts, renderings, and placeholders created or verified",
                "media-library": "Media library created or verified",
                "system": "System settings created or verified",
            }
            for branch in branches:
                await ensure_spec_tree(
                    services,
                    [branch],
                    parent_id=root_node.id,
                    parent_path=root_node.path,
                    root_path=root_node.path,
                    project_name=project_name,
                    default_locale_id=locale.id,
                )
                progress.update(
                    task_id,
                    advance=1,
                    description=section_messages.get(
                        branch.name, f"{branch.display_name or branch.name} section created"
                    ),
                    refresh=True,
                )

            await session.commit()
        progress.update(
            task_id,
            advance=1,
            description=f"Seeding complete for '{project_name}'",
            refresh=True,
        )


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Seed ComposeCMS project data.")
    parser.add_argument("--project", dest="project_name", help="Project name to seed.")
    parser.add_argument(
        "--mode",
        choices=["clean", "patch"],
        help="clean removes the project and recreates it; patch leaves existing nodes in place.",
    )
    parser.add_argument(
        "--no-prompt",
        action="store_true",
        help="Do not prompt when project or mode are provided through flags.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    project_name = args.project_name
    mode = args.mode

    if not project_name and not args.no_prompt:
        project_name = prompt_project_name()
    elif not project_name:
        raise SystemExit("A project name is required when --no-prompt is used.")

    if not mode and not args.no_prompt:
        mode = prompt_mode()
    elif not mode:
        raise SystemExit("A seeding mode is required when --no-prompt is used.")

    asyncio.run(seed(mode, project_name))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
