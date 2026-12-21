# app/infrastructure/security/jose_token_service.py
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from jose import JWTError, jwt

from app.domain.entities.user import User
from app.domain.exceptions import InvalidTokenError
from app.domain.services.token_service import TokenService
from app.infrastructure.config import settings


class JoseTokenService(TokenService):
    def __init__(self) -> None:
        self.secret_key = settings.secret_key
        self.algorithm = settings.algorithm
        self.access_expire_minutes = settings.access_token_expire_minutes
        self.refresh_expire_days = settings.refresh_token_expire_days

    def _create_token(self, data: dict[str, Any], expires_delta: timedelta) -> str:
        to_encode = data.copy()
        to_encode["exp"] = datetime.now(timezone.utc) + expires_delta
        return jwt.encode(to_encode, self.secret_key, algorithm=self.algorithm)

    def create_access_token(self, user: User) -> str:
        return self._create_token(
            data={
                "sub": str(user.id),
                "username": user.username,
                "email": user.email,
                "is_staff": user.is_staff,
                "type": "access",
            },
            expires_delta=timedelta(minutes=self.access_expire_minutes),
        )

    def create_refresh_token(self, user: User) -> str:
        return self._create_token(
            data={"sub": str(user.id), "type": "refresh", "jti": uuid.uuid4().hex},
            expires_delta=timedelta(days=self.refresh_expire_days),
        )

    def decode(self, token: str) -> dict[str, Any]:
        try:
            return jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
        except JWTError as exc:
            raise InvalidTokenError() from exc