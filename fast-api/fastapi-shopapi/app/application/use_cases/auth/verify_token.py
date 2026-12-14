# app/application/use_cases/auth/verify_token.py
from app.domain.exceptions import InvalidTokenError
from app.domain.repositories.token_blacklist_repository import TokenBlacklistRepository
from app.domain.services.token_service import TokenService

_TOKEN_INVALIDO = "Token is invalid or expired."


class VerifyTokenUseCase:
    def __init__(self, blacklist: TokenBlacklistRepository, tokens: TokenService) -> None:
        self.blacklist = blacklist
        self.tokens = tokens

    def execute(self, token: str) -> None:
        try:
            claims = self.tokens.decode(token)
        except Exception as exc:
            raise InvalidTokenError(_TOKEN_INVALIDO) from exc

        jti = claims.get("jti")
        if jti and self.blacklist.exists(jti):
            raise InvalidTokenError(_TOKEN_INVALIDO)