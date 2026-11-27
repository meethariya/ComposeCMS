import uuid
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

if TYPE_CHECKING:
    from app.features.nodes.models import Node


class Media(Base):
    """Media model representing an media item"""

    __tablename__ = "media"

    node_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("nodes.id", ondelete="CASCADE"), nullable=False, index=True, unique=True
    )
    node: Mapped[Node] = relationship("Node", lazy="joined")

    asset_id: Mapped[str] = mapped_column(Text)
    public_id: Mapped[str] = mapped_column(Text)
    secure_url: Mapped[str] = mapped_column(Text)
    version: Mapped[int] = mapped_column(BigInteger)

    height: Mapped[int] = mapped_column(Integer)
    width: Mapped[int] = mapped_column(Integer)
