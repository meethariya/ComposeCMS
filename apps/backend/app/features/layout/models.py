from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey, Integer, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.features.nodes.models import Node
    from app.features.placeholder.models import Placeholder


class LayoutPlaceholder(Base):
    __tablename__ = "layout_placeholders"

    __table_args__ = (
        UniqueConstraint(
            "layout_id",
            "placeholder_id",
            name="uq_layout_placeholder",
        ),
    )

    placeholder_id: Mapped[UUID] = mapped_column(ForeignKey("placeholders.id", ondelete="CASCADE"))
    placeholder: Mapped[Placeholder] = relationship(
        "Placeholder",
        foreign_keys=[placeholder_id],
    )

    layout_id: Mapped[UUID] = mapped_column(ForeignKey("layouts.id", ondelete="CASCADE"))
    layout: Mapped[Layout] = relationship(
        "Layout",
        foreign_keys=[layout_id],
    )

    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)


class Layout(Base):
    """Layout model of a page"""

    __tablename__ = "layouts"

    node_id: Mapped[UUID] = mapped_column(
        ForeignKey("nodes.id", ondelete="CASCADE"), nullable=False, index=True, unique=True
    )
    node: Mapped[Node] = relationship("Node", lazy="joined")

    placeholders: Mapped[list[Placeholder]] = relationship(
        "Placeholder",
        secondary=lambda: LayoutPlaceholder.__table__,
        primaryjoin="Layout.id == LayoutPlaceholder.layout_id",
        secondaryjoin="Placeholder.id == LayoutPlaceholder.placeholder_id",
        viewonly=True,
        lazy="joined",
        order_by="LayoutPlaceholder.sort_order",
    )
