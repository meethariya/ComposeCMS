from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from fastapi.encoders import jsonable_encoder
from pydantic import TypeAdapter
from sqlalchemy import DateTime, String, Text, Uuid, func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql.operators import OperatorType
from sqlalchemy.types import TypeDecorator, TypeEngine

from app.db.base import EdgeBase

from .pydantic_models import ItemFieldModel, PageModel

_page_adapter = TypeAdapter(PageModel)
_fields_adapter = TypeAdapter(list[ItemFieldModel])


class PageJSONB(TypeDecorator[PageModel]):
    """Validate page model on writes and return typed values on reads."""

    impl = JSONB
    cache_ok = True

    def process_bind_param(self, value: PageModel | None, dialect: Any) -> Any:
        if value is None:
            return None

        validated = _page_adapter.validate_python(value)
        return jsonable_encoder(validated, by_alias=True, sqlalchemy_safe=True)

    def process_result_value(self, value: Any | None, dialect: Any) -> PageModel | None:
        if value is None:
            return None

        return _page_adapter.validate_python(value)

    def coerce_compared_value(self, op: OperatorType | None, value: Any) -> TypeEngine[Any]:
        return self.impl_instance.coerce_compared_value(op, value)


class FieldsJSONB(TypeDecorator[list[ItemFieldModel]]):
    """Validate Item field models on writes and return typed values on reads."""

    impl = JSONB
    cache_ok = True

    def process_bind_param(self, value: list[ItemFieldModel] | None, dialect: Any) -> Any:
        if value is None:
            return None

        validated = _fields_adapter.validate_python(value)
        return jsonable_encoder(validated, by_alias=True, sqlalchemy_safe=True)

    def process_result_value(self, value: Any | None, dialect: Any) -> list[ItemFieldModel] | None:
        if value is None:
            return None

        return _fields_adapter.validate_python(value)

    def coerce_compared_value(self, op: OperatorType | None, value: Any) -> TypeEngine[Any]:
        return self.impl_instance.coerce_compared_value(op, value)


class PublishedPage(EdgeBase):
    __tablename__ = "published_pages"

    item_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, unique=True)
    path: Mapped[str] = mapped_column(Text, nullable=False, unique=True)

    presentation: Mapped[PageModel] = mapped_column(PageJSONB(), nullable=False)

    published_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=lambda: datetime.now(UTC),
        nullable=False,
    )


class PublishedItem(EdgeBase):
    __tablename__ = "published_items"

    item_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    path: Mapped[str] = mapped_column(Text, nullable=False, unique=True)

    fields: Mapped[list[ItemFieldModel] | None] = mapped_column(FieldsJSONB(), nullable=True)

    published_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=lambda: datetime.now(UTC),
        nullable=False,
    )
