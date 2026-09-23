from typing import TYPE_CHECKING
from uuid import UUID


from sqlalchemy import ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.features.nodes.models import Node
    from app.features.templates.models import Template
    from app.features.placeholder.models import Placeholder

class RenderingPlaceholder(Base):
    __tablename__ = "rendering_placeholders"

    __table_args__ = (
        UniqueConstraint(
            "rendering_id",
            "placeholder_id",
            name="uq_rendering_placeholder",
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

class Rendering(Base):
    """Rendering model for components"""
    __tablename__ = "renderings"

    node_id: Mapped[UUID] = mapped_column(ForeignKey("nodes.id", ondelete="CASCADE"), nullable=False, index=True, unique=True)
    node: Mapped["Node"] = relationship("Node", lazy="joined")

    component_name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)

    datasource_template_id: Mapped[UUID | None] = mapped_column(ForeignKey("templates.id", ondelete="SET NULL"), nullable=True)
    datasource_template: Mapped["Template | None"] = relationship(
        "Template",
        foreign_keys=[datasource_template_id],
        back_populates="datasource_renderings"
    )

    parameters_template_id: Mapped[UUID | None] = mapped_column(ForeignKey("templates.id", ondelete="SET NULL"), nullable=True)
    parameters_template: Mapped["Template | None"] = relationship(
        "Template",
        foreign_keys=[parameters_template_id],
        back_populates="parameter_renderings"
    )

    placeholders: Mapped[list["Placeholder"]] = relationship(
        "Placeholder",
        secondary=lambda: RenderingPlaceholder.__table__,
        primaryjoin="Rendering.id == RenderingPlaceholder.rendering_id",
        secondaryjoin="Placeholder.id == RenderingPlaceholder.placeholder_id",
        viewonly=True,
    )

