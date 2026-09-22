from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import ForeignKey, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.features.nodes.models import Node
    from app.features.rendering.models import Rendering

class PlaceholderAllowedRendering(Base):
    __tablename__ = "placeholder_allowed_renderings"

    __table_args__ = (
        UniqueConstraint(
            "placeholder_id",
            "rendering_id",
            name="uq_placeholder_allowed_rendering",
        ),
    )

    placeholder_id: Mapped[UUID] = mapped_column(ForeignKey("placeholders.id", ondelete="CASCADE"))
    placeholder: Mapped["Placeholder"] = relationship(
        "Placeholder",
        foreign_keys=[placeholder_id],
    )

    rendering_id: Mapped[UUID] = mapped_column(ForeignKey("renderings.id", ondelete="CASCADE"))
    rendering: Mapped["Rendering"] = relationship(
        "Rendering",
        foreign_keys=[rendering_id],
    )

class Placeholder(Base):
    """Placeholder model"""
    __tablename__ = "placeholders"

    node_id: Mapped[UUID] = mapped_column(ForeignKey("nodes.id", ondelete="CASCADE"), nullable=False, index=True, unique=True)
    node: Mapped["Node"] = relationship("Node", lazy="joined")

    key: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)

    allowed_renderings: Mapped[list["Rendering"]] = relationship(
        argument=lambda: "Rendering",
        secondary=lambda: PlaceholderAllowedRendering.__table__,
        primaryjoin="Placeholder.id == PlaceholderAllowedRendering.placeholder_id",
        secondaryjoin="Rendering.id == PlaceholderAllowedRendering.rendering_id",
        viewonly=True,
    )
