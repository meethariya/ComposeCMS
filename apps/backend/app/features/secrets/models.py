from sqlalchemy import TEXT, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Secret(Base):
    """Secrets model for storing secrets of project"""

    __tablename__ = "secrets"

    key: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)

    value: Mapped[str] = mapped_column(TEXT, nullable=False)
