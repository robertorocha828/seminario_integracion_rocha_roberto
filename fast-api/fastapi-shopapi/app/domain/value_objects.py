# app/domain/value_objects.py
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Generic, TypeVar

T = TypeVar("T")


@dataclass
class Page(Generic[T]):
    """Resultado paginado, independiente de HTTP: construir `next`/`previous`
    (que necesitan la URL de la petición) es responsabilidad de la capa de
    presentación."""

    items: list[T]
    total: int
    page: int
    page_size: int


@dataclass
class UserStats:
    total: int
    active: int
    inactive: int
    staff: int


@dataclass
class ProductStats:
    total_active: int
    total_inactive: int
    out_of_stock: int
    avg_price: float | None
    max_price: Decimal | None
    min_price: Decimal | None
    total_stock: int


@dataclass
class CategoryStatsDetail:
    id: int
    name: str
    num_products: int
    is_active: bool


@dataclass
class CategoryStats:
    total: int
    active: int
    inactive: int
    detail: list[CategoryStatsDetail] = field(default_factory=list)


@dataclass
class OrderStats:
    total_orders: int
    total_revenue: float
    by_status: dict[str, int]