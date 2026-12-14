# app/domain/repositories/user_repository.py
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from app.domain.entities.user import User
from app.domain.value_objects import Page, UserStats


@dataclass
class UserFilters:
    search: str | None = None
    is_staff: bool | None = None
    is_active: bool | None = None
    ordering: str | None = None


class UserRepository(ABC):
    """Puerto: lo que los casos de uso necesitan de la persistencia de usuarios.
    La implementación concreta (SQLAlchemy) vive en infrastructure/persistence.
    """

    @abstractmethod
    def get_by_id(self, user_id: int) -> User | None: ...

    @abstractmethod
    def get_by_username(self, username: str) -> User | None: ...

    @abstractmethod
    def get_by_email(self, email: str) -> User | None: ...

    @abstractmethod
    def exists_by_username(self, username: str, exclude_id: int | None = None) -> bool: ...

    @abstractmethod
    def exists_by_email(self, email: str, exclude_id: int | None = None) -> bool: ...

    @abstractmethod
    def add(self, user: User) -> User: ...

    @abstractmethod
    def update(self, user: User) -> User: ...

    @abstractmethod
    def delete(self, user: User) -> None: ...

    @abstractmethod
    def list(self, filters: UserFilters, page: int, page_size: int) -> Page[User]: ...

    @abstractmethod
    def get_stats(self) -> UserStats: ...