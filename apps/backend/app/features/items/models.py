from __future__ import annotations
import uuid
from typing import Any, TYPE_CHECKING
from sqlalchemy import (
    String,
    Text,
    ForeignKey,
    Integer,
    UniqueConstraint,
    Index,
    CheckConstraint
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.core.validators import NAME_REGEX_PATTERN

if TYPE_CHECKING:
    from app.features.templates.models import Template, TemplateField

class Item(Base):
    """Item model representing an item with its fields."""
    __tablename__ = "items"

    __table_args__ = (
        UniqueConstraint("parent_id", "name", name="uq_name_parent_item"),
        Index("ix_item_parent", "parent_id"),
        Index("ix_item_template", "template_id"),
        CheckConstraint(f"name ~ '{NAME_REGEX_PATTERN}'", name="ck_item_name_format")
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    display_name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    path: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    template_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("templates.id", ondelete="CASCADE"), nullable=False)
    template: Mapped["Template"] = relationship("Template", back_populates="items")

    parent_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("items.id", ondelete="CASCADE"), nullable=True)
    parent: Mapped["Item | None"] = relationship("Item", remote_side=lambda: Item.id, back_populates="children")
    children: Mapped[list["Item"]] = relationship( "Item", back_populates="parent", cascade="all, delete-orphan", passive_deletes=True)

    fields: Mapped[list["ItemField"]] = relationship(back_populates="item", cascade="all, delete-orphan", passive_deletes=True )

class ItemField(Base):
    """Item field model representing a field within an item."""
    __tablename__ = "item_fields"

    __table_args__ = (UniqueConstraint("item_id", "template_field_id", name="uq_item_template_field"),)

    item_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("items.id", ondelete="CASCADE"), nullable=False)
    item: Mapped["Item"] = relationship(back_populates="fields")

    template_field_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("template_fields.id", ondelete="CASCADE"), nullable=False)
    template_field: Mapped["TemplateField"] = relationship("TemplateField", lazy="joined")

    value: Mapped[Any | None] = mapped_column(JSONB, nullable=True)
