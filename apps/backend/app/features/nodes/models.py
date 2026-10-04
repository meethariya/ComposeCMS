import uuid

from sqlalchemy import (
    CheckConstraint,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    text,
)
from sqlalchemy import (
    Enum as SQLEnum,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.field_types import NodeType
from app.core.validators import NAME_REGEX_PATTERN
from app.db.base import Base


class Node(Base):
    """Node model representing a node of the content tree."""

    __tablename__ = "nodes"

    __table_args__ = (
        UniqueConstraint("parent_id", "name", name="uq_name_parent_node"),
        CheckConstraint(f"name ~ '{NAME_REGEX_PATTERN}'", name="ck_node_name_format"),
        Index(
            "uq_one_root_node",
            text("(1)"),
            unique=True,
            postgresql_where=text("parent_id IS NULL"),
        ),
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    display_name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    path: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    sort_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    node_type: Mapped[NodeType] = mapped_column(
        SQLEnum(NodeType), nullable=False, default=NodeType.FOLDER
    )

    parent_id: Mapped[uuid.UUID | None] = mapped_column(
        ForeignKey("nodes.id", ondelete="CASCADE"), nullable=True, index=True
    )
    parent: Mapped[Node | None] = relationship(
        "Node", remote_side=lambda: Node.id, back_populates="children"
    )
    children: Mapped[list[Node]] = relationship(
        "Node", back_populates="parent", cascade="all, delete-orphan", passive_deletes=True
    )
