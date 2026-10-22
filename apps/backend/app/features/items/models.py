from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base

if TYPE_CHECKING:
    from app.features.nodes.models import Node
    from app.features.templates.models import Template, TemplateField


class Item(Base):
    """Item model representing an item with its fields."""

    __tablename__ = "items"

    node_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("nodes.id", ondelete="CASCADE"), nullable=False, index=True, unique=True
    )
    node: Mapped[Node] = relationship("Node", lazy="joined")

    template_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("templates.id", ondelete="CASCADE"), nullable=False, index=True
    )
    template: Mapped[Template] = relationship("Template", back_populates="items")

    fields: Mapped[list[ItemField]] = relationship(
        back_populates="item", cascade="all, delete-orphan", passive_deletes=True
    )

    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class ItemField(Base):
    """Item field model representing a field within an item."""

    __tablename__ = "item_fields"

    __table_args__ = (
        UniqueConstraint("item_id", "template_field_id", name="uq_item_template_field"),
    )

    item_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("items.id", ondelete="CASCADE"), nullable=False
    )
    item: Mapped[Item] = relationship(back_populates="fields")

    template_field_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("template_fields.id", ondelete="CASCADE"), nullable=False
    )
    template_field: Mapped[TemplateField] = relationship("TemplateField", lazy="joined")

    value: Mapped[Any | None] = mapped_column(JSONB, nullable=True)
