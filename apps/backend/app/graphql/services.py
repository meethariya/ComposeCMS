from sqlalchemy.ext.asyncio import AsyncSession

from app.features.templates import (
    TemplateRepository,
    TemplateFieldRepository,
    FieldTypeRepository,
    TemplateService,
    TemplateFieldService,
    FieldTypeService,
)

from app.features.items import (
    ItemRepository,
    ItemService,
    ItemFieldRepository,
    ItemFieldService
)

from app.features.nodes import (
    NodeRepository,
    NodeService,
    NodeUtil
)
from app.features.nodes.copy_service import CopyService

class ServiceFactory:

    def __init__(self, db: AsyncSession):
        self.db = db

        self._nodes: NodeService | None = None
        self._node_util: NodeUtil | None = None
        self._copy: CopyService | None = None

        self._templates: TemplateService | None = None
        self._template_fields: TemplateFieldService | None = None
        self._field_types: FieldTypeService | None = None

        self._items: ItemService | None = None
        self._item_fields: ItemFieldService | None = None

    @property
    def nodes(self) -> NodeService:
        if self._node_util is None:
            self._node_util = NodeUtil(NodeRepository(self.db))

        if self._nodes is None:
            self._nodes = NodeService(
                NodeRepository(self.db),
                self._node_util
            )
        return self._nodes

    @property
    def copy(self) -> CopyService:
        if self._node_util is None:
            self._node_util = NodeUtil(NodeRepository(self.db))

        if self._templates is None:
            self._templates = TemplateService(
                TemplateRepository(self.db)
            )

        if self._items is None:
            self._items = ItemService(
                ItemRepository(self.db),
                ItemFieldRepository(self.db),
                TemplateRepository(self.db),
                self._node_util
            )

        if self._copy is None:
            self._copy = CopyService(
                NodeRepository(self.db),
                NodeUtil(NodeRepository(self.db)),
                self._items,
                self._templates
            )

        return self._copy

    @property
    def templates(self) -> TemplateService:
        if self._node_util is None:
            self._node_util = NodeUtil(NodeRepository(self.db))

        if self._templates is None:
            self._templates = TemplateService(
                TemplateRepository(self.db)
            )
        return self._templates

    @property
    def template_fields(self) -> TemplateFieldService:
        if self._template_fields is None:
            self._template_fields = TemplateFieldService(
                TemplateFieldRepository(self.db),
                FieldTypeRepository(self.db)
            )
        return self._template_fields

    @property
    def field_types(self) -> FieldTypeService:
        if self._field_types is None:
            self._field_types = FieldTypeService(
                FieldTypeRepository(self.db)
            )
        return self._field_types

    @property
    def items(self) -> ItemService:
        if self._node_util is None:
            self._node_util = NodeUtil(NodeRepository(self.db))

        if self._items is None:
            self._items = ItemService(
                ItemRepository(self.db),
                ItemFieldRepository(self.db),
                TemplateRepository(self.db),
                self._node_util
            )
        return self._items

    @property
    def item_fields(self) -> ItemFieldService:
        if self._item_fields is None:
            self._item_fields = ItemFieldService(
                ItemFieldRepository(self.db)
            )
        return self._item_fields
