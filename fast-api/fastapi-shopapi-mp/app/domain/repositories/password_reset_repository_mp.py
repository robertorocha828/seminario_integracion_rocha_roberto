from abc import ABC, abstractmethod
from datetime import datetime

from app.domain.entities.password_reset_token_mp import PasswordResetToken


class PasswordResetRepository(ABC):
    @abstractmethod
    def add(self, token: PasswordResetToken) -> PasswordResetToken: ...

    @abstractmethod
    def get_valid(
        self, user_id: int, token_hash: str, now: datetime
    ) -> PasswordResetToken | None: ...

    @abstractmethod
    def mark_used(self, token: PasswordResetToken) -> None: ...