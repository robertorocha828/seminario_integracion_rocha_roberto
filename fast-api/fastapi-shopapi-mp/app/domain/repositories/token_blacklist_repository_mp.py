from abc import ABC, abstractmethod


class TokenBlacklistRepository(ABC):
    @abstractmethod
    def add(self, jti: str) -> None: ...

    @abstractmethod
    def exists(self, jti: str) -> bool: ...