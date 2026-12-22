# app/application/use_cases/auth/refresh_token.py
from app.application.use_cases.auth.dtos import AuthResult
from app.domain.exceptions import InvalidTokenError
from app.domain.repositories.token_blacklist_repository import TokenBlacklistRepository
from app.domain.repositories.user_repository import UserRepository
from app.domain.services.token_service import TokenService

_TOKEN_INVALIDO = "Token is invalid or expired."


class RefreshTokenUseCase:
    def __init__(
        self,
        users: UserRepository,
        blacklist: TokenBlacklistRepository,
        tokens: TokenService,
    ) -> None:
        self.users = users
        self.blacklist = blacklist
        self.tokens = tokens

    def execute(self, refresh_token: str) -> AuthResult:
        try:
            claims = self.tokens.decode(refresh_token)
        except Exception as exc:
            raise InvalidTokenError(_TOKEN_INVALIDO) from exc

        if claims.get("type") != "refresh":
            raise InvalidTokenError(_TOKEN_INVALIDO)

        jti = claims.get("jti")
        if jti is None or self.blacklist.exists(jti):
            raise InvalidTokenError(_TOKEN_INVALIDO)

        usuario = self.users.get_by_id(int(claims["sub"]))
        if usuario is None:
            raise InvalidTokenError(_TOKEN_INVALIDO)

        self.blacklist.add(jti)

        return AuthResult(
            user=usuario,
            access=self.tokens.create_access_token(usuario),
            refresh=self.tokens.create_refresh_token(usuario),
        )