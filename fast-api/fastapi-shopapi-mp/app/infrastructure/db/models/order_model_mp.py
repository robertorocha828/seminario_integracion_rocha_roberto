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
    from app.infrastructure.db.models.order_item_model_mp import OrderItemModel
    from app.infrastructure.db.models.user_model_mp import UserModel

class OrderModel(Base):
    __tablename__ = "orders"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    status: Mapped[str] = mapped_column(String(20), default="pending")
    total: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    user: Mapped["UserModel"] = relationship()
    items: Mapped[list["OrderItemModel"]] = relationship(
        back_populates="order", cascade="all, delete-orphan"
    )
