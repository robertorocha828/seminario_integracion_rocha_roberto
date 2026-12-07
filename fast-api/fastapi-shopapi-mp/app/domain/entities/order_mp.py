# app/domain/entities/order.py
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal

from app.domain.entities.product_mp import Product
from app.domain.entities.user_mp import User

ORDER_STATUS_CHOICES = ["pending", "confirmed", "shipped", "delivered", "cancelled"]


@dataclass
class OrderItem:
    id: int | None
    order_id: int | None
    product_id: int
    quantity: int
    unit_price: Decimal
    product: Product | None = None

    @property
    def subtotal(self) -> float:
        return float(self.unit_price) * self.quantity


@dataclass
class Order:
    """Tema mp: un Order es la matrícula de un aspirante; sus OrderItem son
    las carreras/servicios contratados (cantidad = semestres)."""

    id: int | None
    user_id: int
    status: str = "pending"
    total: Decimal = Decimal("0")
    created_at: datetime | None = None
    updated_at: datetime | None = None
    user: User | None = None
    items: list[OrderItem] = field(default_factory=list)

    @property
    def num_items(self) -> int:
        return len(self.items)

    def recalculate_total(self) -> None:
        """Regla de negocio: el total SIEMPRE se deriva de los ítems,
        nunca se acepta un total enviado por el cliente."""
        self.total = sum((item.unit_price * item.quantity for item in self.items), Decimal("0"))

    def find_item_by_product(self, product_id: int) -> OrderItem | None:
        return next((item for item in self.items if item.product_id == product_id), None)