from uuid import UUID

from sqlalchemy import (
    ForeignKey,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.features.language.models import Locale
from app.features.nodes.models import Node


class Site(Base):
    """Site model representing the a site details."""

    __tablename__ = "sites"
    __table_args__ = (UniqueConstraint("domain", name="uq_sites_domain"),)

    node_id: Mapped[UUID] = mapped_column(
        ForeignKey("nodes.id", ondelete="CASCADE"), nullable=False, index=True, unique=True
    )
    node: Mapped[Node] = relationship("Node", lazy="joined", foreign_keys=[node_id])

    domain: Mapped[str] = mapped_column(String(512), nullable=False)

    default_locale_id: Mapped[UUID] = mapped_column(
        ForeignKey("locales.id", ondelete="RESTRICT"), nullable=False
    )
    default_locale: Mapped[Locale] = relationship("Locale", lazy="joined")

    locales: Mapped[list[Locale]] = relationship(
        "Locale",
        secondary=lambda: SiteLocale.__table__,
        primaryjoin="Site.id == SiteLocale.site_id",
        secondaryjoin="Locale.id == SiteLocale.locale_id",
        viewonly=True,
        order_by="SiteLocale.created_at",
    )

    root_node_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("nodes.id", ondelete="SET NULL"), nullable=True
    )
    root_node: Mapped[Node | None] = relationship(
        "Node", lazy="joined", foreign_keys=[root_node_id]
    )


class SiteLocale(Base):
    __tablename__ = "site_locales"

    __table_args__ = (
        UniqueConstraint(
            "site_id",
            "locale_id",
            name="uq_site_locale",
        ),
    )

    site_id: Mapped[UUID] = mapped_column(
        ForeignKey("sites.id", ondelete="CASCADE"), nullable=False, index=True
    )
    site: Mapped[Site] = relationship("Site", lazy="joined")

    locale_id: Mapped[UUID] = mapped_column(
        ForeignKey("locales.id", ondelete="CASCADE"), nullable=False
    )
    locale: Mapped[Locale] = relationship("Locale", lazy="joined")
