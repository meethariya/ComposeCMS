from datetime import datetime
from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Text,
)
from sqlalchemy import (
    Enum as SQLEnum,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.field_types.base import PublishStatus
from app.db.base import Base

if TYPE_CHECKING:
    from app.features.items.models import Item


class PublishBatch(Base):
    __tablename__ = "publish_batch"

    jobs: Mapped[list["PublishJob"]] = relationship(
        "PublishJob",
        back_populates="batch",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class PublishJob(Base):
    __tablename__ = "publish_job"

    item_id: Mapped[UUID] = mapped_column(
        ForeignKey("items.id", ondelete="CASCADE"), index=True, nullable=False
    )
    item: Mapped[Item] = relationship("Item", foreign_keys=[item_id])

    batch_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("publish_batch.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    batch: Mapped[PublishBatch | None] = relationship(
        "PublishBatch",
        back_populates="jobs",
    )

    status: Mapped[PublishStatus] = mapped_column(
        SQLEnum(PublishStatus), nullable=False, default=PublishStatus.QUEUED
    )

    include_datasources: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    started_at: Mapped[datetime | None] = mapped_column(default=None, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(default=None, nullable=True)
    heartbeat_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    error: Mapped[str | None] = mapped_column(Text, nullable=True)
