# app/application/use_cases/auth/resolve_current_user.py
from app.domain.entities.user import User
from app.domain.exceptions import UnauthorizedError
from app.domain.repositories.user_repository import UserRepository
from app.domain.services.token_service import TokenService

_CREDENCIALES_INVALIDAS = "Could not validate credentials."


class ResolveCurrentUserUseCase:
    """Decodifica un access token y resuelve el usuario autenticado."""

    def __init__(self, users: UserRepository, tokens: TokenService) -> None:
        self.users = users
        self.tokens = tokens

    def execute(self, access_token: str) -> User:
        try:
            claims = self.tokens.decode(access_token)
        except Exception as exc:  # InvalidTokenError u otra excepción de jose
            raise UnauthorizedError(_CREDENCIALES_INVALIDAS) from exc

        user_id = claims.get("sub")
        if user_id is None:
            raise UnauthorizedError(_CREDENCIALES_INVALIDAS)

        usuario = self.users.get_by_id(int(user_id))
        if usuario is None:
            raise UnauthorizedError(_CREDENCIALES_INVALIDAS)

        return usuario