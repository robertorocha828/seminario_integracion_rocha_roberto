# app/domain/repositories/category_repository.py
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from app.domain.entities.category import Category
from app.domain.value_objects import Page


@dataclass
class CategoryFilters:
    name: str | None = None
    is_active: bool | None = None
    search: str | None = None
    ordering: str | None = None


class CategoryRepository(ABC):
    @abstractmethod
    def get_by_id(self, category_id: int) -> Category | None: ...

    @abstractmethod
    def exists_by_name(self, name: str, exclude_id: int | None = None) -> bool: ...

    @abstractmethod
    def exists_by_slug(self, slug: str, exclude_id: int | None = None) -> bool: ...

    @abstractmethod
    def add(self, category: Category) -> Category: ...

    @abstractmethod
    def update(self, category: Category) -> Category: ...

    @abstractmethod
    def delete(self, category: Category) -> None: ...

    @abstractmethod
    def list(self, filters: CategoryFilters, page: int, page_size: int) -> Page[Category]: ...

    @abstractmethod
    def list_all(self) -> list[Category]: ...