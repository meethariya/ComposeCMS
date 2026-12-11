from sqlalchemy.ext.asyncio import AsyncSession

from app.features.edge.repository import PublishedItemRepository, PublishedPageRepository
from app.features.edge.service import PublishedItemService, PublishedPageService
from app.features.field_types.repository import FieldTypeRepository
from app.features.field_types.service import FieldTypeService
from app.features.items.repository import ItemFieldRepository, ItemRepository
from app.features.items.service import ItemFieldService, ItemService
from app.features.items.util import ItemUtil
from app.features.language.repository import LanguageRepository, LocaleRepository
from app.features.language.service import LanguageService, LocaleService
from app.features.layout.repository import LayoutRepository
from app.features.layout.service import LayoutService
from app.features.media.repository import MediaRepository
from app.features.media.service import MediaService
from app.features.nodes.copy_service import CopyService
from app.features.nodes.repository import NodeRepository
from app.features.nodes.service import NodeService
from app.features.nodes.util import NodeUtil
from app.features.placeholder.repository import PlaceholderRepository
from app.features.placeholder.service import PlaceholderService
from app.features.placement.repository import PlacementRepository
from app.features.placement.service import PlacementService
from app.features.placement.util import PlacementUtil
from app.features.presentation.service import PresentationService
from app.features.publisher.repository import PublishBatchRepository, PublishJobRepository
from app.features.publisher.service import PublishJobService
from app.features.rendering.repository import RenderingRepository
from app.features.rendering.service import RenderingService
from app.features.secrets.repository import SecretRepository
from app.features.secrets.service import SecretService
from app.features.site.repository import SiteLocaleRepository, SiteRepository
from app.features.site.service import SiteService
from app.features.templates.repository import TemplateFieldRepository, TemplateRepository
from app.features.templates.service import (
    TemplateFieldGroupService,
    TemplateFieldService,
    TemplateService,
)
from app.features.templates.util import TemplateUtil


class ServiceFactory:
    def __init__(self, db: AsyncSession):
        self.db = db

        # Repositories
        self._node_repo = NodeRepository(db)
        self._template_repo = TemplateRepository(db)
        self._template_field_repo = TemplateFieldRepository(db)
        self._field_type_repo = FieldTypeRepository(db)
        self._item_repo = ItemRepository(db)
        self._item_field_repo = ItemFieldRepository(db)
        self._media_repository = MediaRepository(db)
        self._rendering_repository = RenderingRepository(db)
        self._placeholder_repository = PlaceholderRepository(db)
        self._layout_repository = LayoutRepository(db)
        self._placement_repository = PlacementRepository(db)
        self._publish_job_repository = PublishJobRepository(db)
        self._publish_batch_repository = PublishBatchRepository(db)
        self._language_repository = LanguageRepository(db)
        self._locale_repository = LocaleRepository(db)
        self._site_repository = SiteRepository(db)
        self._site_locale_repository = SiteLocaleRepository(db)
        self._secret_repository = SecretRepository(db)

        # Utilities
        self._node_util: NodeUtil | None = None
        self._item_util: ItemUtil | None = None
        self._template_util: TemplateUtil | None = None
        self._placement_util: PlacementUtil | None = None

        # Services
        self._nodes: NodeService | None = None
        self._copy: CopyService | None = None

        self._templates: TemplateService | None = None
        self._template_fields: TemplateFieldService | None = None
        self._template_field_groups: TemplateFieldGroupService | None = None
        self._field_types: FieldTypeService | None = None

        self._items: ItemService | None = None
        self._item_fields: ItemFieldService | None = None

        self._media: MediaService | None = None

        self._rendering: RenderingService | None = None

        self._placeholder: PlaceholderService | None = None

        self._layout: LayoutService | None = None

        self._placement: PlacementService | None = None

        self._presentation: PresentationService | None = None

        self._publish_job: PublishJobService | None = None

        self._language: LanguageService | None = None
        self._locale: LocaleService | None = None
        self._site: SiteService | None = None

        self._secret: SecretService | None = None

    # -------------------------------------------------------------------------
    # Utilities
    # -------------------------------------------------------------------------

    @property
    def node_util(self) -> NodeUtil:
        if self._node_util is None:
            self._node_util = NodeUtil(
                self._node_repo,
                self._field_type_repo,
                self._media_repository,
                self._rendering_repository,
                self._placeholder_repository,
            )

        return self._node_util

    @property
    def template_util(self) -> TemplateUtil:
        if self._template_util is None:
            self._template_util = TemplateUtil(
                self._template_repo,
                self._template_field_repo,
                self._field_type_repo,
                self.node_util,
            )

        return self._template_util

    @property
    def item_util(self) -> ItemUtil:
        if self._item_util is None:
            self._item_util = ItemUtil(
                self._item_repo,
                self._item_field_repo,
                self.template_util,
                self._placement_repository,
            )

        return self._item_util

    @property
    def placement_util(self) -> PlacementUtil:
        if self._placement_util is None:
            self._placement_util = PlacementUtil(
                self._placement_repository,
                self._item_repo,
                self._rendering_repository,
                self._placeholder_repository,
                self._layout_repository,
                self._template_repo,
            )

        return self._placement_util

    # -------------------------------------------------------------------------
    # Node
    # -------------------------------------------------------------------------

    @property
    def nodes(self) -> NodeService:
        if self._nodes is None:
            self._nodes = NodeService(
                self._node_repo,
                self.node_util,
                self._locale_repository,
                self._site_repository,
            )

        return self._nodes

    # -------------------------------------------------------------------------
    # Template
    # -------------------------------------------------------------------------

    @property
    def templates(self) -> TemplateService:
        if self._templates is None:
            self._templates = TemplateService(
                self._template_repo,
                self._layout_repository,
                self.template_util,
            )

        return self._templates

    # -------------------------------------------------------------------------
    # Template Field
    # -------------------------------------------------------------------------

    @property
    def template_fields(self) -> TemplateFieldService:
        if self._template_fields is None:
            self._template_fields = TemplateFieldService(
                self._template_field_repo,
                self.template_util,
            )

        return self._template_fields

    # -------------------------------------------------------------------------
    # Template Field Group
    # -------------------------------------------------------------------------

    @property
    def template_field_groups(self) -> TemplateFieldGroupService:
        if self._template_field_groups is None:
            self._template_field_groups = TemplateFieldGroupService(
                self._template_repo,
                self.template_util,
            )

        return self._template_field_groups

    # -------------------------------------------------------------------------
    # Field Type
    # -------------------------------------------------------------------------

    @property
    def field_types(self) -> FieldTypeService:
        if self._field_types is None:
            self._field_types = FieldTypeService(
                self._field_type_repo,
            )

        return self._field_types

    # -------------------------------------------------------------------------
    # Item
    # -------------------------------------------------------------------------

    @property
    def items(self) -> ItemService:
        if self._items is None:
            self._items = ItemService(
                self._item_repo,
                self._item_field_repo,
                self.template_util,
                self.item_util,
                self.node_util,
                self._media_repository,
            )

        return self._items

    # -------------------------------------------------------------------------
    # Item Field
    # -------------------------------------------------------------------------

    @property
    def item_fields(self) -> ItemFieldService:
        if self._item_fields is None:
            self._item_fields = ItemFieldService(self._item_field_repo, self._template_field_repo)

        return self._item_fields

    # -------------------------------------------------------------------------
    # Copy
    # -------------------------------------------------------------------------

    @property
    def copy(self) -> CopyService:
        if self._copy is None:
            self._copy = CopyService(
                self._node_repo,
                self.node_util,
                (
                    self.nodes,
                    self.items,
                    self.templates,
                    self.template_fields,
                    self.template_field_groups,
                    self.media,
                    self.rendering,
                    self.placeholder,
                    self.layout,
                    self.site,
                ),
            )

        return self._copy

    # -------------------------------------------------------------------------
    # Media
    # -------------------------------------------------------------------------

    @property
    def media(self) -> MediaService:
        if self._media is None:
            self._media = MediaService(self._media_repository, self.node_util)

        return self._media

    # -------------------------------------------------------------------------
    # Rendering
    # -------------------------------------------------------------------------

    @property
    def rendering(self) -> RenderingService:
        if self._rendering is None:
            self._rendering = RenderingService(
                self.node_util,
                self.template_util,
                self._rendering_repository,
                self._placeholder_repository,
            )

        return self._rendering

    # -------------------------------------------------------------------------
    # Placeholder
    # -------------------------------------------------------------------------

    @property
    def placeholder(self) -> PlaceholderService:
        if self._placeholder is None:
            self._placeholder = PlaceholderService(
                self._placeholder_repository,
                self._rendering_repository,
                self.node_util,
            )

        return self._placeholder

    # -------------------------------------------------------------------------
    # Layout
    # -------------------------------------------------------------------------

    @property
    def layout(self) -> LayoutService:
        if self._layout is None:
            self._layout = LayoutService(
                self._layout_repository, self._placeholder_repository, self.node_util
            )

        return self._layout

    # -------------------------------------------------------------------------
    # Placement
    # -------------------------------------------------------------------------

    @property
    def placements(self) -> PlacementService:
        if self._placement is None:
            self._placement = PlacementService(self._placement_repository, self.placement_util)

        return self._placement

    # -------------------------------------------------------------------------
    # Presentation
    # -------------------------------------------------------------------------

    @property
    def presentation(self) -> PresentationService:
        if self._presentation is None:
            self._presentation = PresentationService(self.item_util, self._placement_repository)

        return self._presentation

    # -------------------------------------------------------------------------
    # PublishJob
    # -------------------------------------------------------------------------

    @property
    def publish_job(self) -> PublishJobService:
        if self._publish_job is None:
            self._publish_job = PublishJobService(
                self._publish_job_repository,
                self._publish_batch_repository,
                self._media_repository,
                self.item_util,
                self.node_util,
            )

        return self._publish_job

    # -------------------------------------------------------------------------
    # Language
    # -------------------------------------------------------------------------

    @property
    def language(self) -> LanguageService:
        if self._language is None:
            self._language = LanguageService(self._language_repository)

        return self._language

    # -------------------------------------------------------------------------
    # Locale
    # -------------------------------------------------------------------------

    @property
    def locale(self) -> LocaleService:
        if self._locale is None:
            self._locale = LocaleService(self._locale_repository, self._language_repository)

        return self._locale

    # -------------------------------------------------------------------------
    # Site
    # -------------------------------------------------------------------------

    @property
    def site(self) -> SiteService:
        if self._site is None:
            self._site = SiteService(
                self._site_repository,
                self._locale_repository,
                self._site_locale_repository,
                self.node_util,
            )

        return self._site

    # -------------------------------------------------------------------------
    # Secret
    # -------------------------------------------------------------------------

    @property
    def secret(self) -> SecretService:
        if self._secret is None:
            self._secret = SecretService(
                self._secret_repository,
            )

        return self._secret


class EdgeServiceFactory:
    def __init__(self, db: AsyncSession):
        self.db = db

        # Repositories
        self._published_page_repo = PublishedPageRepository(db)
        self._published_item_repo = PublishedItemRepository(db)

        # Services
        self._published_pages: PublishedPageService | None = None
        self._published_items: PublishedItemService | None = None

    # -------------------------------------------------------------------------
    # Published Pages
    # -------------------------------------------------------------------------

    @property
    def published_pages(self) -> PublishedPageService:
        if self._published_pages is None:
            self._published_pages = PublishedPageService(
                self._published_page_repo,
                self._published_item_repo,
            )

        return self._published_pages

    # -------------------------------------------------------------------------
    # Published Items
    # -------------------------------------------------------------------------

    @property
    def published_items(self) -> PublishedItemService:
        if self._published_items is None:
            self._published_items = PublishedItemService(
                self._published_item_repo,
            )

        return self._published_items


class WorkerServiceFactory:
    def __init__(self, authoring_db: AsyncSession, edge_db: AsyncSession):

        # Repositories
        self._node_repo = NodeRepository(authoring_db)
        self._template_repo = TemplateRepository(authoring_db)
        self._template_field_repo = TemplateFieldRepository(authoring_db)
        self._field_type_repo = FieldTypeRepository(authoring_db)
        self._item_repo = ItemRepository(authoring_db)
        self._item_field_repo = ItemFieldRepository(authoring_db)
        self._media_repository = MediaRepository(authoring_db)
        self._rendering_repository = RenderingRepository(authoring_db)
        self._placeholder_repository = PlaceholderRepository(authoring_db)
        self._publish_job_repository = PublishJobRepository(authoring_db)
        self._publish_batch_repository = PublishBatchRepository(authoring_db)
        self._placement_repository = PlacementRepository(authoring_db)

        self._published_page_repo = PublishedPageRepository(edge_db)
        self._published_item_repo = PublishedItemRepository(edge_db)

        self._node_util = None
        self._template_util = None
        self._item_util = None

        self._publish_job = None
        self._published_pages = None

    @property
    def node_util(self) -> NodeUtil:
        if self._node_util is None:
            self._node_util = NodeUtil(
                self._node_repo,
                self._field_type_repo,
                self._media_repository,
                self._rendering_repository,
                self._placeholder_repository,
            )

        return self._node_util

    @property
    def template_util(self) -> TemplateUtil:
        if self._template_util is None:
            self._template_util = TemplateUtil(
                self._template_repo,
                self._template_field_repo,
                self._field_type_repo,
                self.node_util,
            )

        return self._template_util

    @property
    def item_util(self) -> ItemUtil:
        if self._item_util is None:
            self._item_util = ItemUtil(
                self._item_repo,
                self._item_field_repo,
                self.template_util,
                self._placement_repository,
            )

        return self._item_util

    @property
    def publish_job(self) -> PublishJobService:
        if self._publish_job is None:
            self._publish_job = PublishJobService(
                self._publish_job_repository,
                self._publish_batch_repository,
                self._media_repository,
                self.item_util,
                self.node_util,
            )

        return self._publish_job

    @property
    def published_pages(self) -> PublishedPageService:
        if self._published_pages is None:
            self._published_pages = PublishedPageService(
                self._published_page_repo,
                self._published_item_repo,
            )

        return self._published_pages
