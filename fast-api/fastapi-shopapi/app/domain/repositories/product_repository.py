# app/domain/repositories/product_repository.py
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal

from app.domain.entities.product import Product
from app.domain.value_objects import Page


@dataclass
class ProductFilters:
    name: str | None = None
    price_min: Decimal | None = None
    price_max: Decimal | None = None
    stock_min: int | None = None
    stock_max: int | None = None
    category_id: int | None = None
    category_name: str | None = None
    is_active: bool | None = None
    search: str | None = None
    ordering: str | None = None


class ProductRepository(ABC):
    @abstractmethod
    def get_by_id(self, product_id: int) -> Product | None: ...

    @abstractmethod
    def add(self, product: Product) -> Product: ...

    @abstractmethod
    def update(self, product: Product) -> Product: ...

    @abstractmethod
    def delete(self, product: Product) -> None: ...

    @abstractmethod
    def list(self, filters: ProductFilters, page: int, page_size: int) -> Page[Product]: ...

    @abstractmethod
    def list_available(self, page: int, page_size: int) -> Page[Product]:
        """Productos con stock > 0 y activos, ordenados por nombre."""

    @abstractmethod
    def list_active_by_category(
        self, category_id: int, page: int, page_size: int
    ) -> Page[Product]: ...

    @abstractmethod
    def count_active_by_category(self, category_id: int) -> int: ...

    @abstractmethod
    def list_active(self) -> list[Product]: ...

    @abstractmethod
    def count_inactive(self) -> int: ...