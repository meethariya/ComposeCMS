from sqlalchemy import (
    Enum as SQLEnum,
)
from sqlalchemy import (
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.field_types.base import StorageType
from app.db.base import Base


class FieldType(Base):
    """Field type model representing the type of a template field."""

    __tablename__ = "field_types"

    name: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    display_name: Mapped[str] = mapped_column(String(50), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    storage_type: Mapped[StorageType] = mapped_column(
        SQLEnum(StorageType), nullable=False, default=StorageType.STRING
    )
