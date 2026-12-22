from __future__ import annotations
from typing import TYPE_CHECKING
# app/infrastructure/db/models.py
"""Modelos ORM de SQLAlchemy — detalle de infraestructura (Frameworks & Drivers).
No son las entidades de dominio: los mappers en
`app/infrastructure/persistence/mappers.py` traducen entre ambos mundos."""

from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.db.database_mp import Base



if TYPE_CHECKING:
    from app.infrastructure.db.models import ProductModel

class CategoryModel(Base):
    __tablename__ = "categories"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    slug: Mapped[str] = mapped_column(String(110), unique=True)
    description: Mapped[str] = mapped_column(default="")
    is_active: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    products: Mapped[list["ProductModel"]] = relationship(back_populates="category")
