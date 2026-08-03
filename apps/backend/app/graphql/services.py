from sqlalchemy.ext.asyncio import AsyncSession

from app.features.templates import (
    TemplateRepository,
    TemplateFieldRepository,
    FieldTypeRepository,
    TemplateService,
    TemplateFieldService,
    FieldTypeService,
)


class ServiceFactory:

    def __init__(self, db: AsyncSession):
        self.db = db
        self._templates = None
        self._template_fields = None
        self._field_types = None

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
