# app/domain/services/token_service.py
from abc import ABC, abstractmethod
from typing import Any

from app.domain.entities.user import User


class TokenService(ABC):
    """Puerto de emisión/validación de JWT. La implementación concreta
    (python-jose) vive en infrastructure/security."""

    @abstractmethod
    def create_access_token(self, user: User) -> str: ...

    @abstractmethod
    def create_refresh_token(self, user: User) -> str: ...

    @abstractmethod
    def decode(self, token: str) -> dict[str, Any]:
        """Lanza `domain.exceptions.InvalidTokenError` si el token no es válido."""