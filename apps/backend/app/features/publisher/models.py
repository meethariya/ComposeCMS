from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import DateTime, String, Text, Uuid
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import EdgeBase


class PublishedPage(EdgeBase):
    __tablename__ = "published_pages"

    item_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    display_name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    path: Mapped[str] = mapped_column(Text, nullable=False, unique=True)

    template_id: Mapped[UUID] = mapped_column(Uuid, nullable=False)
    template_name: Mapped[str] = mapped_column(String(255), nullable=False)
    template_display_name: Mapped[str] = mapped_column(String(255), nullable=False)
    template_path: Mapped[str] = mapped_column(Text, nullable=False, unique=True)

    layout_name: Mapped[str] = mapped_column(String(255), nullable=False)

    presentation: Mapped[Any] = mapped_column(JSONB, nullable=False)

    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)


class PublishedItem(EdgeBase):
    __tablename__ = "published_items"

    item_id: Mapped[UUID] = mapped_column(Uuid, nullable=False, unique=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    path: Mapped[str] = mapped_column(Text, nullable=False, unique=True)

    fields: Mapped[Any | None] = mapped_column(JSONB, nullable=True)

    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
