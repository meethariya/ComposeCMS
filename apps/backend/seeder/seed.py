import asyncio
import posixpath
import sys
from typing import Literal
from uuid import UUID

from rich.progress import (
    BarColumn,
    Progress,
    SpinnerColumn,
    TaskID,
    TaskProgressColumn,
    TextColumn,
    TimeElapsedColumn,
    TimeRemainingColumn,
)
from rich.table import Column
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession
from strawberry.scalars import JSON

from app.core.exceptions import NotFoundError
from app.core.field_types.base import NodeType
from app.db.edge_models import EdgeBase
from app.db.models import Base
from app.features.field_types.graphql import CreateFieldTypeInput
from app.features.field_types.models import FieldType
from app.features.items.graphql import ItemFieldInput, ItemInput, ItemType, PublishItemInput
from app.features.language.graphql import CreateLanguageInput, CreateLocaleInput, LanguageType
from app.features.layout.graphql import CreateLayoutInput, LayoutType, UpdateLayoutInput
from app.features.nodes.graphql import CreateNodeInput, NodeTypeType
from app.features.nodes.models import Node
from app.features.placeholder.graphql import CreatePlaceholderInput, PlaceholderType
from app.features.placement.graphql import CreatePlacementInput, PlacementOrder, PlacementPosition
from app.features.publisher.worker import PublishWorker
from app.features.rendering.graphql import CreateRenderingInput, UpdateRenderingInput
from app.features.secrets.graphql import CreateSecretInput
from app.features.secrets.util import generate_secret
from app.features.site.graphql import CreateSiteInput, SiteType, UpdateSiteInput
from app.features.templates.graphql import (
    TemplateDesignerFieldInput,
    TemplateDesignerGroupInput,
    TemplateDesignerInput,
    TemplateType,
    UpdateTemplateInput,
)
from app.graphql.services import ServiceFactory

from .config import create_db_session, create_edge_session
from .util import (
    DEFAULT_FIELD_TYPES,
    EXCLUDED_TABLES,
    LOCALE_DEFINITIONS,
    STORAGE_TYPE_BY_NAME,
    PlacementDefinition,
    datasources_definitions,
    normalize_seed_name,
    placement_definitions,
    rendering_definitions,
    template_field_definitions,
)

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())


async def generate_editing_secret(
    services: ServiceFactory,
    progress: Progress,
    task_id: TaskID,
) -> None:
    secret = await services.secret.get_by_key("composecms-editing-secret")
    if secret is None:
        value = generate_secret()
        print(f"Generated editing secret: {value}")

        await services.secret.create(
            CreateSecretInput(
                key="composecms-editing-secret",
                value=value,
            )
        )

    progress.update(
        task_id,
        advance=1,
        description="Created editing secret",
        refresh=True,
    )


async def fetch_template(
    services: ServiceFactory, root: Node, template_path: str
) -> TemplateType | None:
    try:
        template = await services.templates.get_by_path(
            posixpath.join(root.path, "templates", template_path)
        )
    except NotFoundError:
        template = None

    return template


async def publish_home_page(
    services: ServiceFactory,
    progress: Progress,
    task_id: TaskID,
    home_page: ItemType,
) -> None:
    progress.update(
        task_id,
        advance=None,
        description="Publishing home page",
        refresh=True,
    )
    job = await services.publish_job.create_publish_job(
        PublishItemInput(
            item_id=home_page.id,
            include_children=False,
            include_datasources=True,
        )
    )

    worker = PublishWorker("seeder-worker")
    await worker.process_job(job.id)

    progress.update(
        task_id,
        advance=1,
        description="Home page published",
        refresh=True,
    )


async def ensure_placements(
    services: ServiceFactory,
    progress: Progress,
    task_id: TaskID,
    home_page: ItemType,
    data_folder: NodeTypeType,
) -> None:
    definitions = placement_definitions()

    def count_placements(
        definitions: tuple[PlacementDefinition, ...],
    ) -> int:
        return sum(1 + count_placements(definition.children) for definition in definitions)

    total = count_placements(definitions)
    created = 0

    # Capture the progress value before this task begins.
    base_progress = progress.tasks[task_id].completed

    existing = await services.placements.get_by_item_id_and_placeholder(
        home_page.id, "headless-main"
    )

    if existing:
        progress.update(
            task_id,
            completed=base_progress + 1,
            description="Placements already exist on Home page.",
            refresh=True,
        )
        return

    async def create_placements(
        definitions: tuple[PlacementDefinition, ...],
        parent_placement_id: UUID | None = None,
    ) -> None:
        nonlocal created

        for definition in definitions:
            rendering = await services.rendering.get_by_component_name(definition.component_name)
            if rendering is None:
                raise ValueError(f"Rendering '{definition.component_name}' not found.")

            datasource = await services.items.get_by_path(
                posixpath.join(data_folder.path, definition.datasource_name)
            )
            if datasource is None:
                raise ValueError(f"Datasource '{definition.datasource_name}' not found.")

            placeholder_key = definition.placeholder_key

            if parent_placement_id is not None:
                placeholder_key = f"{placeholder_key}##{parent_placement_id}"

            placement = await services.placements.create(
                CreatePlacementInput(
                    item_id=home_page.id,
                    rendering_id=rendering.id,
                    datasource_id=datasource.id,
                    placeholder_key=placeholder_key,
                    order=PlacementOrder(position=PlacementPosition.LAST),
                )
            )

            created += 1

            progress.update(
                task_id,
                completed=base_progress + (created / total),
                description=(
                    f"Creating placement: {definition.datasource_name}. {created}/{total}"
                ),
                refresh=True,
            )

            if definition.children:
                await create_placements(
                    definition.children,
                    placement.id,
                )

    await create_placements(definitions)


async def ensure_datasources_for_placements(
    services: ServiceFactory,
    progress: Progress,
    task_id: TaskID,
    home_page_data: NodeTypeType,
    project_name: str,
) -> None:
    datasource_config = datasources_definitions(project_name)
    base_progress = progress.tasks[task_id].completed
    total_datasources = len(datasource_config)

    for index, datasource in enumerate(datasource_config, start=1):
        rendering = await services.rendering.get_by_component_name(datasource["component_name"])
        if rendering is None:
            raise ValueError(f"Rendering {datasource['component_name']} not found")

        datasource_template_id = rendering.datasource_template_id
        if datasource_template_id is None:
            raise ValueError(
                f"No valid datasource for rendering {datasource['component_name']} found."
            )

        template_fields = await services.templates.util.get_effective_fields(datasource_template_id)
        field_name_lookup = {field.node.name: field for field in template_fields}
        try:
            item = await services.items.get_by_path(f"{home_page_data.path}/{datasource['name']}")
        except NotFoundError:
            item = None
        if item is None:
            item = await services.items.create(
                ItemInput(
                    node=CreateNodeInput(
                        name=datasource["name"],
                        display_name=datasource["display_name"],
                        description=datasource["description"],
                        sort_order=datasource["sort_order"],
                        node_type=NodeType.ITEM,
                        parent_id=home_page_data.id,
                    ),
                    template_id=datasource_template_id,
                )
            )

        for field in datasource["fields"]:
            template_field = field_name_lookup.get(normalize_seed_name(field["name"]), None)
            if template_field is None:
                raise ValueError(
                    f"Template field: {field['name']} not found "
                    f"for template_id: {datasource_template_id}"
                )

            item_field = await services.item_fields.get_by_item_id_and_template_field_id(
                item.id, template_field.id
            )
            if item_field is not None:
                continue

            value = field["value"]
            if isinstance(value, str) and value.startswith("MEDIA:"):
                media_filename = value.split("MEDIA:", 1)[1]
                media_node_id: NodeTypeType = (
                    await services.media.upload_image_and_create_media_node(media_filename)
                )
                value = {"media_id": media_node_id.id, "alt": media_filename.split(".")[0]}
            await services.item_fields.create(
                ItemFieldInput(
                    item_id=item.id, template_field_id=template_field.id, value=JSON(value)
                )
            )

        progress.update(
            task_id,
            completed=base_progress + (index / total_datasources),
            description=(
                f"Datasource creation: Created {datasource['name']}. {index}/{total_datasources}"
            ),
            refresh=True,
        )


async def ensure_pages(
    db: AsyncSession,
    services: ServiceFactory,
    progress: Progress,
    task_id: TaskID,
    home: NodeTypeType,
    project_name: str,
) -> tuple[ItemType, NodeTypeType]:
    base_progress = progress.tasks[task_id].completed
    total_pages = 3

    root = (await db.execute(select(Node).where(Node.parent_id.is_(None)))).scalar_one()

    home_template = await fetch_template(services, root, f"{project_name}/home")
    if home_template is None:
        raise ValueError("Home template not found")

    try:
        home_page = await services.items.get_by_path(f"{home.path}/home")
    except NotFoundError:
        home_page = None

    if home_page is None:
        home_page = await services.items.create(
            ItemInput(
                node=CreateNodeInput(
                    name="home",
                    display_name="Home",
                    description="Home page",
                    node_type=NodeType.ITEM,
                    parent_id=home.id,
                    sort_order=0,
                ),
                template_id=home_template.id,
            )
        )

    home_page_data = await services.nodes.get_by_path(f"{home_page.node.path}/data")
    if home_page_data is None:
        home_page_data = await validate_path_and_create_folder(
            services,
            f"{home_page.node.path}/data",
            CreateNodeInput(
                name="data",
                display_name="Data",
                parent_id=home_page.node.id,
                node_type=NodeType.FOLDER,
                sort_order=0,
                description="Contains all the datasources for Home Page",
            ),
        )

    progress.update(
        task_id,
        completed=base_progress + (1 / total_pages),
        description=f"Page creation: Created home. {1}/{total_pages}",
        refresh=True,
    )

    article_page = await services.items.get_by_path(f"{home_page.node.path}/article")
    if article_page is None:
        article_template = await fetch_template(services, root, f"{project_name}/article")

        if article_template is None:
            raise ValueError("Article template not found") from None

        await services.items.create(
            ItemInput(
                node=CreateNodeInput(
                    name="article",
                    display_name="Article",
                    description="Articles page",
                    node_type=NodeType.ITEM,
                    parent_id=home_page.node.id,
                    sort_order=100,
                ),
                template_id=article_template.id,
            )
        )

    progress.update(
        task_id,
        completed=base_progress + (2 / total_pages),
        description=f"Page creation: Created article. {2}/{total_pages}",
        refresh=True,
    )

    author_page = await services.items.get_by_path(f"{home_page.node.path}/author")
    if author_page is None:
        author_template = await fetch_template(services, root, f"{project_name}/author")
        if author_template is None:
            raise ValueError("Author template not found") from None

        await services.items.create(
            ItemInput(
                node=CreateNodeInput(
                    name="author",
                    display_name="Author",
                    description="Authors page",
                    node_type=NodeType.ITEM,
                    parent_id=home_page.node.id,
                    sort_order=200,
                ),
                template_id=author_template.id,
            )
        )

    await db.commit()

    progress.update(
        task_id,
        completed=base_progress + (3 / total_pages),
        description=f"Page creation: Created author. {3}/{total_pages}",
        refresh=True,
    )

    return home_page, home_page_data


async def validate_path_and_create_folder(
    services: ServiceFactory, path: str, create_node: CreateNodeInput
) -> NodeTypeType:
    db_node = await services.nodes.get_by_path(path)

    if db_node is None:
        db_node = await services.nodes.create(create_node)

    return db_node


async def ensure_folders_under_site(
    db: AsyncSession, services: ServiceFactory, progress: Progress, task_id: TaskID, site: SiteType
) -> NodeTypeType:
    base_progress = progress.tasks[task_id].completed
    total_folders = 6

    async def validate_and_increment_progress(
        name: str,
        display_name: str,
        order: int,
        description: str,
        progress_count: int,
    ) -> NodeTypeType:
        node = await validate_path_and_create_folder(
            services,
            f"{site.node.path}/{name}",
            CreateNodeInput(
                name=name,
                display_name=display_name,
                parent_id=site.node.id,
                node_type=NodeType.FOLDER,
                sort_order=order,
                description=description,
            ),
        )
        progress.update(
            task_id,
            completed=base_progress + (progress_count / total_folders),
            description=f"Site Folder creation: Created {display_name}",
            refresh=True,
        )

        return node

    home = await validate_and_increment_progress(
        "home",
        "Home",
        0,
        "Contains all the pages",
        1,
    )

    await services.site.update(site.id, UpdateSiteInput(root_node_id=home.id))

    await validate_and_increment_progress(
        "media",
        "Media",
        100,
        "Contains all the media assets of this site.",
        2,
    )

    await validate_and_increment_progress(
        "data",
        "Data",
        200,
        "Contains all the common datasources of this site.",
        3,
    )

    await validate_and_increment_progress(
        "dictionary",
        "Dictionary",
        300,
        "Dictionary for this site.",
        4,
    )

    await validate_and_increment_progress(
        "presentation",
        "Presentation",
        400,
        "Contains all the presentation config for this site.",
        5,
    )

    await validate_and_increment_progress(
        "settings",
        "Settings",
        500,
        "Contains all the settings for this site.",
        6,
    )

    await db.commit()

    return home


async def ensure_site(
    db: AsyncSession,
    services: ServiceFactory,
    progress: Progress,
    task_id: TaskID,
    project_name: str,
) -> SiteType:
    site = await services.site.get_by_path(
        posixpath.join("/root", "content", "collection", project_name)
    )

    if site is None:
        try:
            collection_folder = await services.nodes.get_by_path(
                posixpath.join("/root", "content", "collection")
            )
        except NotFoundError:
            collection_folder = None

        if collection_folder is None:
            raise ValueError("Collection folder not found")

        try:
            en_us_locale = await services.locale.get_by_code("en-us")
        except NotFoundError:
            en_us_locale = None

        if en_us_locale is None:
            raise ValueError("Default locale not found")

        site = await services.site.create(
            CreateSiteInput(
                node=CreateNodeInput(
                    name=project_name,
                    display_name=project_name,
                    description=f"Site for {project_name}. Contains all pages under this.",
                    node_type=NodeType.SITE,
                    parent_id=collection_folder.id,
                    sort_order=0,
                ),
                default_locale_id=en_us_locale.id,
                domain=f"https://{project_name}.com",
            )
        )

        await db.commit()

    progress.update(
        task_id,
        advance=1,
        description="Site created",
        refresh=True,
    )

    return site


async def assign_layout_to_template(
    db: AsyncSession,
    services: ServiceFactory,
    progress: Progress,
    task_id: TaskID,
    layout: LayoutType,
) -> None:
    try:
        template = await services.templates.get_by_path(
            posixpath.join("/root", "templates", "system", "page")
        )
    except NotFoundError:
        template = None

    if template is None:
        raise ValueError("Page template not found")

    await services.templates.update(template.id, UpdateTemplateInput(layout_id=layout.id))

    await db.commit()

    progress.update(
        task_id,
        advance=1,
        description="Assigned headless layout to page template",
        refresh=True,
    )


async def ensure_layout(
    db: AsyncSession,
    services: ServiceFactory,
    progress: Progress,
    task_id: TaskID,
) -> LayoutType:
    try:
        layout = await services.layout.get_by_path(
            posixpath.join("/root", "layout", "layouts", "system", "headless")
        )
    except NotFoundError:
        layout = None

    if layout is None:
        layout_parent = await services.nodes.get_by_path(
            posixpath.join(
                "/root",
                "layout",
                "layouts",
                "system",
            )
        )
        if layout_parent is None:
            raise ValueError("Layout parent folder not found.")

        layout = await services.layout.create(
            CreateLayoutInput(
                node=CreateNodeInput(
                    name="headless",
                    display_name="Headless layout",
                    description="Default layout for all headless pages",
                    node_type=NodeType.LAYOUT,
                    parent_id=layout_parent.id,
                    sort_order=0,
                )
            )
        )

        headless_header = await services.placeholder.get_by_key("headless-header")
        headless_main = await services.placeholder.get_by_key("headless-main")
        headless_footer = await services.placeholder.get_by_key("headless-footer")

        if headless_header is None or headless_main is None or headless_footer is None:
            raise ValueError("headless placeholders not found")

        await services.layout.update(
            layout.node_id,
            UpdateLayoutInput(
                placeholder_ids=[headless_header.id, headless_main.id, headless_footer.id]
            ),
        )

    await db.commit()

    progress.update(
        task_id,
        advance=1,
        description="Layout created",
        refresh=True,
    )

    return layout


async def ensure_renderings(
    db: AsyncSession,
    services: ServiceFactory,
    progress: Progress,
    task_id: TaskID,
) -> None:
    base_progress = progress.tasks[task_id].completed
    feature_rendering_folder = await services.nodes.get_by_path(
        posixpath.join("/root", "layout", "renderings", "feature")
    )
    if feature_rendering_folder is None:
        raise ValueError("Feature rendering folder not found.")

    renderings_data = rendering_definitions()

    for index, rendering_data in enumerate(renderings_data, start=1):
        rendering = await services.rendering.get_by_component_name(rendering_data["component_name"])
        if rendering is None:
            datasource_template_id = None
            if "datasource_template_path" in rendering_data:
                datasource_template = await services.templates.get_by_path(
                    posixpath.join(
                        "/root", "templates", "feature", rendering_data["datasource_template_path"]
                    )
                )
                if datasource_template is None:
                    datasource_template_path = rendering_data["datasource_template_path"]
                    raise ValueError(f"Datasource template '{datasource_template_path}' not found.")
                datasource_template_id = datasource_template.id

            parameters_template_id = None
            if "parameters_template_path" in rendering_data:
                parameters_template = await services.templates.get_by_path(
                    posixpath.join(
                        "/root", "templates", "feature", rendering_data["parameters_template_path"]
                    )
                )
                if parameters_template is None:
                    parameters_template_path = rendering_data["parameters_template_path"]
                    raise ValueError(f"Parameters template '{parameters_template_path}' not found.")
                parameters_template_id = parameters_template.id

            rendering = await services.rendering.create(
                CreateRenderingInput(
                    node=CreateNodeInput(
                        name=rendering_data["name"],
                        display_name=rendering_data["display_name"],
                        description=rendering_data["description"],
                        sort_order=rendering_data["sort_order"],
                        parent_id=feature_rendering_folder.id,
                        node_type=NodeType.RENDERING,
                    ),
                    component_name=rendering_data["component_name"],
                    datasource_template_id=datasource_template_id,
                    parameters_template_id=parameters_template_id,
                )
            )

            if len(rendering_data["placeholder_keys"]) > 0:
                placeholder_ids = []

                for placeholder_key in rendering_data["placeholder_keys"]:
                    placeholder = await services.placeholder.get_by_key(placeholder_key)
                    if placeholder is None:
                        raise ValueError(f"Placeholder '{placeholder_key}' not found.")
                    placeholder_ids.append(placeholder.id)

                await services.rendering.update(
                    rendering.node_id, UpdateRenderingInput(placeholder_ids=placeholder_ids)
                )

        progress.update(
            task_id,
            completed=base_progress + (index / len(renderings_data)),
            description=(
                f"Created Rendering {rendering_data['component_name']}: "
                f"{index}/{len(renderings_data)}"
            ),
            refresh=True,
        )

    await db.commit()


async def ensure_placeholders(
    db: AsyncSession,
    services: ServiceFactory,
    progress: Progress,
    task_id: TaskID,
) -> None:
    base_progress = progress.tasks[task_id].completed
    total_placeholders = 5

    async def validate_placeholder_and_increment_progress(
        key: str,
        display_name: str,
        parent_node: NodeTypeType,
        description: str,
        order: int,
        progress_count: int,
    ) -> PlaceholderType:
        placeholder = await services.placeholder.get_by_key(key)
        if placeholder is None:
            placeholder = await services.placeholder.create(
                CreatePlaceholderInput(
                    node=CreateNodeInput(
                        name=key,
                        display_name=display_name,
                        parent_id=parent_node.id,
                        node_type=NodeType.PLACEHOLDER,
                        description=description,
                        sort_order=order,
                    ),
                    key=key,
                )
            )
        progress.update(
            task_id,
            completed=base_progress + (progress_count / total_placeholders),
            description=f"Created Placeholders {key}: {progress_count}/{total_placeholders}",
            refresh=True,
        )
        return placeholder

    system_placeholder_folder = await services.nodes.get_by_path(
        posixpath.join("/root", "layout", "placeholders", "system")
    )
    if system_placeholder_folder is None:
        raise ValueError("System placeholder folder not found.")

    await validate_placeholder_and_increment_progress(
        "headless-header",
        "Headless Header",
        system_placeholder_folder,
        "Placeholder for the headless header.",
        0,
        1,
    )

    await validate_placeholder_and_increment_progress(
        "headless-main",
        "Headless Main",
        system_placeholder_folder,
        "Placeholder for the headless main.",
        100,
        2,
    )

    await validate_placeholder_and_increment_progress(
        "headless-footer",
        "Headless Footer",
        system_placeholder_folder,
        "Placeholder for the headless footer.",
        200,
        3,
    )

    bg_con_placeholder_folder = await services.nodes.get_by_path(
        posixpath.join("/root", "layout", "placeholders", "feature", "background-container")
    )
    if bg_con_placeholder_folder is None:
        raise ValueError("Feature background container placeholder folder not found.")

    await validate_placeholder_and_increment_progress(
        "background-container",
        "Background Container",
        bg_con_placeholder_folder,
        "Placeholder for the background container.",
        0,
        4,
    )

    col_con_placeholder_folder = await services.nodes.get_by_path(
        posixpath.join("/root", "layout", "placeholders", "feature", "column-container")
    )
    if col_con_placeholder_folder is None:
        raise ValueError("Feature column container placeholder folder not found.")

    for i in range(12):
        await validate_placeholder_and_increment_progress(
            f"column-control-{i + 1}",
            f"Column Control {i + 1}",
            col_con_placeholder_folder,
            "Placeholder for the column control 1.",
            (i + 1) * 100,
            5,
        )

    await db.commit()


async def fetch_or_create_template(
    services: ServiceFactory, root: Node, template_path: str
) -> tuple[TemplateType, bool]:
    created = False
    template = await fetch_template(services, root, template_path)

    if template is None:
        parent_path = posixpath.join(root.path, "templates", template_path.rsplit("/", 1)[0])
        template_parent = await services.nodes.get_by_path(parent_path)
        if template_parent is None:
            raise ValueError(f"Parent node for template '{template_path}' not found.")

        template = await services.templates.create(
            CreateNodeInput(
                name=normalize_seed_name(template_path.split("/")[-1]),
                display_name=template_path.split("/")[-1],
                parent_id=template_parent.id,
                node_type=NodeType.TEMPLATE,
            )
        )
        created = True

    return (template, created)


async def ensure_template_base_templates(
    db: AsyncSession,
    services: ServiceFactory,
    progress: Progress,
    task_id: TaskID,
    project_name: str,
) -> None:
    base_progress = progress.tasks[task_id].completed
    total_template_updates = 4

    async def update_template_and_progress(
        template: TemplateType,
        base_template_ids: list[UUID],
        progress_step: int,
        progress_description: str,
    ) -> TemplateType:
        updated_template = await services.templates.update(
            template.id, UpdateTemplateInput(base_templates=base_template_ids)
        )

        if updated_template is None:
            raise ValueError(f"Template: {template.node.name} not found")

        progress.update(
            task_id,
            completed=base_progress + (progress_step / total_template_updates),
            description=progress_description,
            refresh=True,
        )

        return updated_template

    root = (await db.execute(select(Node).where(Node.parent_id.is_(None)))).scalar_one()

    seo_template = await fetch_template(services, root, "system/seo")
    if seo_template is None:
        raise ValueError("SEO template not found")

    page_template = await fetch_template(services, root, "system/page")
    if page_template is None:
        raise ValueError("Page template not found")

    page_template = await update_template_and_progress(
        page_template, [seo_template.id], 1, "Added SEO as base template for page."
    )

    home_template = await fetch_template(services, root, f"{project_name}/home")
    article_template = await fetch_template(services, root, f"{project_name}/article")
    author_template = await fetch_template(services, root, f"{project_name}/author")

    if home_template is None:
        raise ValueError("Home template not found")
    home_template = await update_template_and_progress(
        home_template, [page_template.id], 2, "Added Page as base template for Home."
    )

    if article_template is None:
        raise ValueError("Article template not found")
    article_template = await update_template_and_progress(
        article_template, [page_template.id], 3, "Added Page as base template for Article."
    )

    if author_template is None:
        raise ValueError("Author template not found")
    author_template = await update_template_and_progress(
        author_template, [page_template.id], 4, "Added Page as base template for Author."
    )

    await db.commit()


async def ensure_templates(
    db: AsyncSession,
    services: ServiceFactory,
    progress: Progress,
    task_id: TaskID,
    project_name: str,
) -> None:
    root = (await db.execute(select(Node).where(Node.parent_id.is_(None)))).scalar_one()

    field_types = (await db.execute(select(FieldType))).scalars().all()
    field_type_ids = {field.name: field.id for field in field_types}

    templates = template_field_definitions(project_name)
    total_templates = len(templates)
    base_progress = progress.tasks[task_id].completed

    for count, (template_path, groups) in enumerate(templates.items(), start=1):
        designer_groups = []

        template, created = await fetch_or_create_template(services, root, template_path)
        if created:
            for group_name, fields in groups:
                designer_fields = []

                for field_name, field_type_name in fields:
                    field_type_id = field_type_ids.get(field_type_name)
                    if field_type_id is None:
                        raise ValueError(f"Field type '{field_type_name}' not found.")

                    designer_fields.append(
                        TemplateDesignerFieldInput(
                            name=normalize_seed_name(field_name),
                            field_type_id=field_type_id,
                            source=None,
                            is_shared=False,
                            is_unversioned=False,
                        )
                    )

                designer_groups.append(
                    TemplateDesignerGroupInput(
                        name=normalize_seed_name(group_name),
                        fields=designer_fields,
                    )
                )

            await services.templates.template_designer(
                TemplateDesignerInput(
                    template_id=template.id,
                    groups=designer_groups,
                )
            )

        progress.update(
            task_id,
            completed=base_progress + (count / total_templates),
            description=f"Templates creation: {template.node.name}: {count}/{total_templates}",
            refresh=True,
        )

    await db.commit()


async def ensure_folder_structure(
    db: AsyncSession,
    services: ServiceFactory,
    progress: Progress,
    task_id: TaskID,
    project_name: str,
) -> None:
    base_progress = progress.tasks[task_id].completed
    total_folders = 33

    async def validate_and_increment_progress(
        name: str,
        display_name: str,
        parent_node: NodeTypeType | None,
        order: int,
        description: str,
        progress_count: int,
        progress_description: str,
    ) -> NodeTypeType:
        node = await validate_path_and_create_folder(
            services,
            f"/{name}" if parent_node is None else f"{parent_node.path}/{name}",
            CreateNodeInput(
                name=name,
                display_name=display_name,
                parent_id=parent_node.id if parent_node is not None else None,
                node_type=NodeType.FOLDER,
                sort_order=order,
                description=description,
            ),
        )
        progress.update(
            task_id,
            completed=base_progress + (progress_count / total_folders),
            description=progress_description,
            refresh=True,
        )

        return node

    root_node = await validate_and_increment_progress(
        "root",
        "Root",
        None,
        0,
        "Root node of the complete content tree.",
        1,
        "Folder creation: Created root",
    )

    content_node = await validate_and_increment_progress(
        "content",
        "Content",
        root_node,
        0,
        "Contains all the content, including datasources, sites & pages",
        2,
        "Folder creation: Created content",
    )

    await validate_and_increment_progress(
        "collection",
        "Collection",
        content_node,
        0,
        "Collection of all the sites",
        3,
        "Folder creation: Created collection",
    )

    template_node = await validate_and_increment_progress(
        "templates",
        "Templates",
        root_node,
        100,
        "Contains all the templates",
        4,
        "Folder creation: Created templates",
    )

    await validate_and_increment_progress(
        "system",
        "System",
        template_node,
        0,
        "Contains all the system templates",
        5,
        "Folder creation: Created system template",
    )

    feature_template_node = await validate_and_increment_progress(
        "feature",
        "Feature",
        template_node,
        100,
        "Contains all the feature templates",
        6,
        "Folder creation: Created feature template",
    )

    await validate_and_increment_progress(
        "image",
        "Image",
        feature_template_node,
        0,
        "Templates for the image rendering",
        7,
        "Folder creation: Created image feature template",
    )

    await validate_and_increment_progress(
        "title",
        "Title",
        feature_template_node,
        100,
        "Templates for the title rendering",
        8,
        "Folder creation: Created title feature template",
    )

    await validate_and_increment_progress(
        "rich-text",
        "Rich Text",
        feature_template_node,
        200,
        "Templates for the rich text rendering",
        9,
        "Folder creation: Created rich text feature template",
    )

    await validate_and_increment_progress(
        "background-container",
        "Background Container",
        feature_template_node,
        300,
        "Templates for the background container rendering",
        10,
        "Folder creation: Created background container feature template",
    )

    await validate_and_increment_progress(
        "media-text",
        "Media Text",
        feature_template_node,
        400,
        "Templates for the media text rendering",
        11,
        "Folder creation: Created media text feature template",
    )

    await validate_and_increment_progress(
        "column-control",
        "Column Control",
        feature_template_node,
        500,
        "Templates for the column control rendering",
        12,
        "Folder creation: Created column control feature template",
    )

    await validate_and_increment_progress(
        project_name,
        project_name,
        template_node,
        200,
        f"Contains all the {project_name} templates",
        13,
        f"Folder creation: Created {project_name} template",
    )

    layout_node = await validate_and_increment_progress(
        "layout",
        "Layout",
        root_node,
        200,
        "Contains all the layouts, renderings and placeholders",
        14,
        "Folder creation: Created layout",
    )

    layouts_layout_node = await validate_and_increment_progress(
        "layouts",
        "Layouts",
        layout_node,
        0,
        "Contains all the layouts",
        15,
        "Folder creation: Created layouts",
    )

    await validate_and_increment_progress(
        "system",
        "System",
        layouts_layout_node,
        0,
        "Contains all the system layouts",
        16,
        "Folder creation: Created system layouts",
    )

    await validate_and_increment_progress(
        project_name,
        project_name,
        layouts_layout_node,
        100,
        f"Contains all the {project_name} layouts",
        17,
        f"Folder creation: Created {project_name} layouts",
    )

    rendering_layout_node = await validate_and_increment_progress(
        "renderings",
        "Renderings",
        layout_node,
        100,
        "Contains all the renderings",
        18,
        "Folder creation: Created renderings",
    )

    await validate_and_increment_progress(
        "feature",
        "Feature",
        rendering_layout_node,
        0,
        "Contains all the feature renderings",
        19,
        "Folder creation: Created feature renderings",
    )

    await validate_and_increment_progress(
        project_name,
        project_name,
        rendering_layout_node,
        100,
        f"Contains all the {project_name} renderings",
        20,
        f"Folder creation: Created {project_name} renderings",
    )

    placeholder_layout_node = await validate_and_increment_progress(
        "placeholders",
        "Placeholders",
        layout_node,
        200,
        "Contains all the placeholders",
        21,
        "Folder creation: Created placeholders",
    )

    await validate_and_increment_progress(
        project_name,
        project_name,
        rendering_layout_node,
        100,
        f"Contains all the {project_name} renderings",
        22,
        f"Folder creation: Created {project_name} renderings",
    )

    placeholder_layout_node = await validate_and_increment_progress(
        "placeholders",
        "Placeholders",
        layout_node,
        200,
        "Contains all the placeholders",
        23,
        "Folder creation: Created placeholders",
    )

    await validate_and_increment_progress(
        "system",
        "System",
        placeholder_layout_node,
        0,
        "Contains all the system placeholders",
        24,
        "Folder creation: Created system placeholders",
    )

    feature_placeholder = await validate_and_increment_progress(
        "feature",
        "Feature",
        placeholder_layout_node,
        100,
        "Contains all the feature placeholders",
        25,
        "Folder creation: Created feature placeholders",
    )

    await validate_and_increment_progress(
        "background-container",
        "Background Container",
        feature_placeholder,
        0,
        "Contains placeholder for background container rendering",
        26,
        "Folder creation: Created background-container placeholders",
    )

    await validate_and_increment_progress(
        "column-container",
        "Column Container",
        feature_placeholder,
        100,
        "Contains placeholders for column container rendering",
        27,
        "Folder creation: Created column-container placeholders",
    )

    await validate_and_increment_progress(
        project_name,
        project_name,
        placeholder_layout_node,
        200,
        f"Contains all the {project_name} placeholders",
        28,
        f"Folder creation: Created {project_name} placeholders",
    )

    media_node = await validate_and_increment_progress(
        "media",
        "Media Library",
        root_node,
        300,
        "Contains all the media assets, including images, videos, and documents.",
        29,
        "Folder creation: Created media library",
    )

    await validate_and_increment_progress(
        "system",
        "System",
        media_node,
        0,
        "Contains all the system media assets",
        30,
        "Folder creation: Created system media folder",
    )

    await validate_and_increment_progress(
        project_name,
        project_name,
        media_node,
        100,
        f"Contains all the {project_name} media assets",
        31,
        f"Folder creation: Created {project_name} media folder",
    )

    system_node = await validate_and_increment_progress(
        "system",
        "System",
        root_node,
        400,
        "Contains all the system configuration.",
        32,
        "Folder creation: Created system folder",
    )

    await validate_and_increment_progress(
        "settings",
        "Settings",
        system_node,
        0,
        "Contains all the system configuration.",
        33,
        "Folder creation: Created settings folder",
    )

    await db.commit()


async def ensure_default_locales(
    db: AsyncSession,
    services: ServiceFactory,
    progress: Progress,
    task_id: TaskID,
) -> None:
    languages: dict[str, LanguageType] = {}
    locales = {locale.code: locale for locale in await services.locale.get_all()}

    for definition in LOCALE_DEFINITIONS:
        language_code = definition["language_code"]
        locale_code = definition["locale_code"]

        if language_code not in languages:
            language = await services.language.get_by_code(language_code)

            if language is None:
                language = await services.language.create(
                    CreateLanguageInput(
                        name=definition["language_name"],
                        native_name=definition["native_name"],
                        code=language_code,
                    )
                )

            languages[language_code] = language

        if locale_code not in locales:
            locale = await services.locale.create(
                CreateLocaleInput(
                    language_id=languages[language_code].id,
                    code=locale_code,
                    name=definition["locale_name"],
                )
            )

            locales[locale_code] = locale

    await db.commit()

    progress.update(
        task_id,
        advance=1,
        description="Created locales",
        refresh=True,
    )


async def ensure_default_field_types(
    db: AsyncSession, services: ServiceFactory, progress: Progress, task_id: TaskID
) -> None:
    base_progress = progress.tasks[task_id].completed
    default_field_len = len(DEFAULT_FIELD_TYPES)

    # Fetch all existing names in 1 query instead of N queries
    existing_names = set((await db.execute(select(FieldType.name))).scalars().all())

    for index, field in enumerate(DEFAULT_FIELD_TYPES):
        if field["name"] not in existing_names:
            await services.field_types.create(
                CreateFieldTypeInput(
                    name=field["name"],
                    display_name=field["display_name"],
                    description=field["description"],
                    storage_type=STORAGE_TYPE_BY_NAME[field["storage_type"]],
                )
            )

        progress.update(
            task_id,
            completed=base_progress + ((index + 1) / default_field_len),
            description=f"Creating field type {index + 1}/{default_field_len}",
            refresh=True,
        )

    await db.commit()


async def clear_database(db: AsyncSession, db_type: Literal["EDGE", "NEON"]) -> None:
    if db_type == "NEON":
        table_names = [name for name in Base.metadata.tables.keys() if name not in EXCLUDED_TABLES]
    else:
        table_names = [
            name for name in EdgeBase.metadata.tables.keys() if name not in EXCLUDED_TABLES
        ]
    if not table_names:
        return
    quoted = ", ".join(f'"{name}"' for name in table_names)
    await db.execute(text(f"TRUNCATE TABLE {quoted} RESTART IDENTITY CASCADE"))
    await db.commit()


async def clear_db_step(
    db: AsyncSession, progress: Progress, task_id: TaskID, mode: Literal["CLEAN", "PATCH"]
) -> None:
    if mode == "CLEAN":
        await clear_database(db, "NEON")
        progress.update(
            task_id,
            advance=0.5,
            description="Clean mode: Authoring database cleaned",
            refresh=True,
        )

        async for edge_db in create_edge_session():
            await clear_database(edge_db, "EDGE")

        progress.update(
            task_id,
            advance=0.5,
            description="Clean mode: Edge database cleaned",
            refresh=True,
        )
    else:
        progress.update(
            task_id,
            advance=1,
            description="Patch mode: data preserved",
            refresh=True,
        )


async def seed(mode: Literal["CLEAN", "PATCH"], project_name: str) -> None:

    desc_col = Column(width=50, no_wrap=True, overflow="ellipsis")
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}", table_column=desc_col),
        BarColumn(bar_width=40, complete_style="green", finished_style="bold bright_green"),
        TaskProgressColumn(),
        TimeElapsedColumn(),
        TimeRemainingColumn(),
        transient=False,
    ) as progress:
        task_id = progress.add_task("Starting seeder", total=17)
        progress.refresh()

        async for db in create_db_session():
            services = ServiceFactory(db)

            await clear_db_step(db, progress, task_id, mode)

            await ensure_default_field_types(db, services, progress, task_id)

            await ensure_default_locales(db, services, progress, task_id)

            await ensure_folder_structure(db, services, progress, task_id, project_name)

            await ensure_templates(db, services, progress, task_id, project_name)

            await ensure_template_base_templates(db, services, progress, task_id, project_name)

            await ensure_placeholders(db, services, progress, task_id)

            await ensure_renderings(db, services, progress, task_id)

            layout = await ensure_layout(db, services, progress, task_id)

            await assign_layout_to_template(db, services, progress, task_id, layout)

            site = await ensure_site(db, services, progress, task_id, project_name)

            site_home = await ensure_folders_under_site(db, services, progress, task_id, site)

            home_page, home_page_data = await ensure_pages(
                db, services, progress, task_id, site_home, project_name
            )

            await ensure_datasources_for_placements(
                services, progress, task_id, home_page_data, project_name
            )

            await ensure_placements(services, progress, task_id, home_page, home_page_data)

            await publish_home_page(services, progress, task_id, home_page)

            await generate_editing_secret(services, progress, task_id)

        progress.update(
            task_id,
            description=f"Seeder completed for {project_name}",
            refresh=True,
        )
