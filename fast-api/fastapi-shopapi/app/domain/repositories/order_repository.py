# app/domain/repositories/order_repository.py
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import date

from app.domain.entities.order import Order
from app.domain.value_objects import Page


@dataclass
class OrderFilters:
    status: str | None = None
    from_date: date | None = None
    to_date: date | None = None
    ordering: str | None = None
    user_id: int | None = None  # se aplica cuando quien consulta no es staff


class OrderRepository(ABC):
    @abstractmethod
    def get_by_id(self, order_id: int) -> Order | None: ...

    @abstractmethod
    def add(self, order: Order) -> Order: ...

    @abstractmethod
    def update(self, order: Order) -> Order: ...

    @abstractmethod
    def delete(self, order: Order) -> None: ...

    @abstractmethod
    def list(self, filters: OrderFilters, page: int, page_size: int) -> Page[Order]: ...

    @abstractmethod
    def list_all(self) -> list[Order]: ...

    @abstractmethod
    def count_by_user(self, user_id: int) -> int: ...