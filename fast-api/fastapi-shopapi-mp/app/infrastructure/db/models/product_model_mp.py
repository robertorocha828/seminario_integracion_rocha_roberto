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
    from app.infrastructure.db.models.category_model_mp import CategoryModel

class ProductModel(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(default="")
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    stock: Mapped[int] = mapped_column(default=0)
    is_active: Mapped[bool] = mapped_column(default=True)
    image: Mapped[str | None] = mapped_column(String(255), nullable=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id", ondelete="RESTRICT"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    category: Mapped["CategoryModel"] = relationship(back_populates="products")
