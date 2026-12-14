# app/application/use_cases/auth/login.py
from app.application.use_cases.auth.dtos import AuthResult
from app.domain.exceptions import UnauthorizedError
from app.domain.repositories.user_repository import UserRepository
from app.domain.services.password_hasher import PasswordHasher
from app.domain.services.token_service import TokenService

_INVALID_CREDENTIALS = "Invalid username or password."


class LoginUseCase:
    def __init__(
        self,
        users: UserRepository,
        hasher: PasswordHasher,
        tokens: TokenService,
    ) -> None:
        self.users = users
        self.hasher = hasher
        self.tokens = tokens

    def execute(self, username: str, password: str) -> AuthResult:
        usuario = self.users.get_by_username(username)
        if usuario is None or not self.hasher.verify(password, usuario.hashed_password):
            raise UnauthorizedError(_INVALID_CREDENTIALS)

        return AuthResult(
            user=usuario,
            access=self.tokens.create_access_token(usuario),
            refresh=self.tokens.create_refresh_token(usuario),
        )