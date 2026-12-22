# app/domain/entities/product.py
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from app.domain.entities.category_mp import Category

TAX_RATE = Decimal("0.15")


@dataclass
class Product:
    """Tema mp: un Product es un ítem del catálogo del instituto — una carrera
    (ej. name="Desarrollo de Software", price=480.00 por semestre, stock=cupos)
    o un servicio (ej. "Curso de nivelación")."""

    id: int | None
    name: str
    price: Decimal
    category_id: int
    description: str = ""
    stock: int = 0
    is_active: bool = True
    image: str | None = None
    category: Category | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @property
    def price_with_tax(self) -> float:
        """Regla de negocio: IVA del 15 % sobre el precio base."""
        return float(round(self.price * (1 + TAX_RATE), 2))

    @property
    def in_stock(self) -> bool:
        return self.stock > 0