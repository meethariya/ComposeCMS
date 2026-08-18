from __future__ import annotations
import uuid
from typing import Any, TYPE_CHECKING
from sqlalchemy import (
    String,
    Text,
    ForeignKey,
    Integer,
    Float,
    Boolean,
    UniqueConstraint,
    Enum as SQLEnum,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base
from app.core.field_types import StorageType

if TYPE_CHECKING:
    from app.features.items.models import Item
    from app.features.nodes.models import Node

class TemplateBaseTemplates(Base):
    """Association table for template inheritance, linking templates to their base templates."""
    __tablename__ = "template_base_templates"

    __table_args__ = (UniqueConstraint("template_id", "base_template_id", name="uq_template_base_template"),)

    template_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("templates.id", ondelete="CASCADE"))
    template: Mapped["Template"] = relationship("Template",foreign_keys=[template_id])

    base_template_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("templates.id", ondelete="CASCADE"))
    base_template: Mapped["Template"] = relationship("Template", foreign_keys=[base_template_id])

class Template(Base):
    """Template model representing a template with its fields."""
    __tablename__ = "templates"

    node_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("nodes.id", ondelete="CASCADE"), nullable=False, index=True, unique=True)
    node: Mapped["Node"] = relationship("Node", lazy="joined")

    fields: Mapped[list["TemplateField"]] = relationship(
        back_populates="template",
        cascade="all, delete-orphan",
        passive_deletes=True,
        order_by="Node.sort_order"
    )
    items: Mapped[list["Item"]] = relationship(
        back_populates="template",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    base_templates: Mapped[list["Template"]] = relationship(
        argument = lambda: Template,
        secondary = lambda: TemplateBaseTemplates.__table__,
        primaryjoin="Template.id == TemplateBaseTemplates.template_id",
        secondaryjoin="Template.id == TemplateBaseTemplates.base_template_id",
        viewonly=True,
    )

class FieldType(Base):
    """Field type model representing the type of a template field."""
    __tablename__ = "field_types"

    name: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    display_name: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    storage_type: Mapped[StorageType] = mapped_column(
        SQLEnum(StorageType),
        nullable=False,
        default=StorageType.STRING
    )

class TemplateField(Base):
    """Template field model representing a field within a template."""
    __tablename__ = "template_fields"

    node_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("nodes.id", ondelete="CASCADE"), nullable=False, index=True, unique=True)
    node: Mapped["Node"] = relationship("Node", lazy="joined")

    template_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("templates.id", ondelete="CASCADE"), nullable=False)
    template: Mapped["Template"] = relationship(back_populates="fields")

    field_type_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("field_types.id", ondelete="CASCADE"), nullable=False)
    field_type: Mapped["FieldType"] = relationship("FieldType", lazy="joined")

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
