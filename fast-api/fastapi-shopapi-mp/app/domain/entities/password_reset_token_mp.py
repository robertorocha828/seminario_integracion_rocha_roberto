# app/domain/entities/password_reset_token.py
from dataclasses import dataclass
from datetime import datetime


@dataclass
class PasswordResetToken:
    id: int | None
    user_id: int
    token_hash: str
    expires_at: datetime
    created_at: datetime | None = None
    used_at: datetime | None = None

    def is_valid(self, now: datetime) -> bool:
        return self.used_at is None and self.expires_at > now