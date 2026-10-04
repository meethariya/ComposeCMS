from __future__ import annotations

import uuid
from typing import TYPE_CHECKING, Any

from sqlalchemy import (
    Boolean,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base

if TYPE_CHECKING:
    from app.features.field_types.models import FieldType
    from app.features.items.models import Item
    from app.features.layout.models import Layout
    from app.features.nodes.models import Node
    from app.features.rendering.models import Rendering


class TemplateBaseTemplates(Base):
    """Association table for template inheritance, linking templates to their base templates."""

    __tablename__ = "template_base_templates"

    __table_args__ = (
        UniqueConstraint("template_id", "base_template_id", name="uq_template_base_template"),
        UniqueConstraint(
            "template_id",
            "sort_order",
            name="uq_template_base_template_sort_order",
        ),
    )

    template_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("templates.id", ondelete="CASCADE"))
    template: Mapped[Template] = relationship("Template", foreign_keys=[template_id])

    base_template_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("templates.id", ondelete="CASCADE")
    )
    base_template: Mapped[Template] = relationship("Template", foreign_keys=[base_template_id])

    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)


class Template(Base):
    """Template model representing a template with its fields."""

    __tablename__ = "templates"

    node_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("nodes.id", ondelete="CASCADE"), nullable=False, index=True, unique=True
    )
    node: Mapped[Node] = relationship("Node", lazy="joined")

    items: Mapped[list[Item]] = relationship(
        back_populates="template",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    datasource_renderings: Mapped[list[Rendering]] = relationship(
        "Rendering",
        foreign_keys="Rendering.datasource_template_id",
        back_populates="datasource_template",
    )

    parameter_renderings: Mapped[list[Rendering]] = relationship(
        "Rendering",
        foreign_keys="Rendering.parameters_template_id",
        back_populates="parameters_template",
    )

    base_templates: Mapped[list[Template]] = relationship(
        argument=lambda: Template,
        secondary=lambda: TemplateBaseTemplates.__table__,
        primaryjoin="Template.id == TemplateBaseTemplates.template_id",
        secondaryjoin="Template.id == TemplateBaseTemplates.base_template_id",
        viewonly=True,
    )

    layout_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("layouts.id", ondelete="SET NULL"), nullable=True
    )
    layout: Mapped[Layout | None] = relationship(
        "Layout",
        foreign_keys=[layout_id],
    )


class TemplateField(Base):
    """Template field model representing a field within a template."""

    __tablename__ = "template_fields"

    node_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("nodes.id", ondelete="CASCADE"), nullable=False, index=True, unique=True
    )
    node: Mapped[Node] = relationship("Node", lazy="joined")

    field_type_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("field_types.id", ondelete="CASCADE"), nullable=False
    )
    field_type: Mapped[FieldType] = relationship("FieldType", lazy="joined")

    source: Mapped[str | None] = mapped_column(String(255), nullable=True)
    default_value: Mapped[Any | None] = mapped_column(JSONB, nullable=True)

    is_shared: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_unversioned: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    is_required: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    regex: Mapped[str | None] = mapped_column(Text, nullable=True)
    min_length: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_length: Mapped[int | None] = mapped_column(Integer, nullable=True)
    min_value: Mapped[int | None] = mapped_column(Integer, nullable=True)
    max_value: Mapped[int | None] = mapped_column(Integer, nullable=True)
