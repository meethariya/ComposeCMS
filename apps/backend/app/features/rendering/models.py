from typing import TYPE_CHECKING
from uuid import UUID


from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.features.nodes.models import Node
    from app.features.templates.models import Template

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

