from uuid import UUID

from sqlalchemy import (
    ForeignKey,
    String,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Language(Base):
    """Language model representing the a language details."""

    __tablename__ = "languages"

    name: Mapped[str] = mapped_column(String(50), nullable=False)
    native_name: Mapped[str | None] = mapped_column(String(50), nullable=True)
    code: Mapped[str] = mapped_column(String(2), nullable=False, unique=True)


class Locale(Base):
    """Locale model representing the a locale details."""

    __tablename__ = "locales"

    language_id: Mapped[UUID] = mapped_column(
        ForeignKey("languages.id", ondelete="CASCADE"), nullable=False
    )
    language: Mapped[Language] = relationship("Language", lazy="joined")

    code: Mapped[str] = mapped_column(String(35), nullable=False, unique=True)

    name: Mapped[str] = mapped_column(String(50), nullable=False)
