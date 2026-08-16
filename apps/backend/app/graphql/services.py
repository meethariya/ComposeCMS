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
    NodeService
)

class ServiceFactory:

    def __init__(self, db: AsyncSession):
        self.db = db

        self._nodes = None

        self._templates = None
        self._template_fields = None
        self._field_types = None

        self._items = None
        self._item_fields = None

    @property
    def nodes(self) -> NodeService:
        if self._nodes is None:
            self._nodes = NodeService(
                NodeRepository(self.db)
            )
        return self._nodes

    @property
    def templates(self) -> TemplateService:
        if self._templates is None:
            self._templates = TemplateService(
                TemplateRepository(self.db)
            )
        return self._templates

    @property
    def template_fields(self) -> TemplateFieldService:
        if self._field_types is None:
            self._field_types = FieldTypeService(
                FieldTypeRepository(self.db)
            )
        if self._template_fields is None:
            self._template_fields = TemplateFieldService(
                TemplateFieldRepository(self.db),
                field_type_repository=self._field_types.repository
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
        if self._items is None:
            self._items = ItemService(
                ItemRepository(self.db),
                ItemFieldRepository(self.db),
                TemplateRepository(self.db)
            )
        return self._items

    @property
    def item_fields(self) -> ItemFieldService:
        if self._item_fields is None:
            self._item_fields = ItemFieldService(
                ItemFieldRepository(self.db)
            )
        return self._item_fields
