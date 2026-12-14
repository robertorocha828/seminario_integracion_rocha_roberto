# app/application/use_cases/auth/logout.py
from app.domain.exceptions import SimpleError
from app.domain.repositories.token_blacklist_repository import TokenBlacklistRepository
from app.domain.services.token_service import TokenService


class LogoutUseCase:
    def __init__(self, blacklist: TokenBlacklistRepository, tokens: TokenService) -> None:
        self.blacklist = blacklist
        self.tokens = tokens

    def execute(self, refresh_token: str | None) -> str:
        if not refresh_token:
            raise SimpleError("Refresh token is required.")

        try:
            claims = self.tokens.decode(refresh_token)
            jti = claims["jti"]
        except Exception as exc:
            raise SimpleError("Token is invalid or expired.") from exc

        if self.blacklist.exists(jti):
            raise SimpleError("Token is invalid or expired.")

        self.blacklist.add(jti)
        return "Session closed successfully."