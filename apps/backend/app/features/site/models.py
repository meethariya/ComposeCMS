from uuid import UUID

from sqlalchemy import (
    ForeignKey,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.features.language.models import Locale
from app.features.nodes.models import Node


class Site(Base):
    """Site model representing the a site details."""

    __tablename__ = "sites"

    node_id: Mapped[UUID] = mapped_column(
        ForeignKey("nodes.id", ondelete="CASCADE"), nullable=False, index=True, unique=True
    )
    node: Mapped[Node] = relationship("Node", lazy="joined")

    default_locale_id: Mapped[UUID] = mapped_column(
        ForeignKey("locales.id", ondelete="RESTRICT"), nullable=False
    )
    default_locale: Mapped[Locale] = relationship("Locale", lazy="joined")
