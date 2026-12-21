# app/infrastructure/db/models.py
"""Modelos ORM de SQLAlchemy — detalle de infraestructura (Frameworks & Drivers).
No son las entidades de dominio: los mappers en
`app/infrastructure/persistence/mappers.py` traducen entre ambos mundos."""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.db.database_mp import Base


class BlacklistedTokenModel(Base):
    __tablename__ = "blacklisted_tokens"

    id: Mapped[int] = mapped_column(primary_key=True)
    jti: Mapped[str] = mapped_column(String(36), unique=True, index=True)
    blacklisted_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )