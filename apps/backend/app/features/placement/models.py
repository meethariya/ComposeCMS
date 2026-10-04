from typing import TYPE_CHECKING, Any
from uuid import UUID

from sqlalchemy import ForeignKey, Index, Integer, String, UniqueConstraint
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.features.items.models import Item
    from app.features.rendering.models import Rendering


class Placement(Base):
    __tablename__ = "placements"

    __table_args__ = (
        UniqueConstraint(
            "item_id",
            "placeholder_key",
            "sort_order",
            name="uq_placement_order",
        ),
        Index("ix_placements_item_id", "item_id"),
        Index("ix_placements_placeholder", "placeholder_key"),
    )

    item_id: Mapped[UUID] = mapped_column(ForeignKey("items.id", ondelete="CASCADE"))
    item: Mapped[Item] = relationship("Item", foreign_keys=[item_id])

    rendering_id: Mapped[UUID] = mapped_column(ForeignKey("renderings.id", ondelete="CASCADE"))
    rendering: Mapped[Rendering] = relationship("Rendering", foreign_keys=[rendering_id])

    placeholder_key: Mapped[str] = mapped_column(String(255), nullable=False)

    datasource_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("items.id", ondelete="SET NULL"), nullable=True
    )
    datasource: Mapped[Item | None] = relationship("Item", foreign_keys=[datasource_id])

    params: Mapped[Any | None] = mapped_column(JSONB, nullable=True)

    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
