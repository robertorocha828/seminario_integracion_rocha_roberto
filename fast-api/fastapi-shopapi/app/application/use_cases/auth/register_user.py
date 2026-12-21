# app/application/use_cases/auth/register_user.py
from datetime import datetime, timezone

from app.application.use_cases.auth.dtos import AuthResult
from app.domain.entities.user import User
from app.domain.exceptions import FieldValidationError
from app.domain.repositories.user_repository import UserRepository
from app.domain.services.password_hasher import PasswordHasher
from app.domain.services.token_service import TokenService


class RegisterUserUseCase:
    def __init__(
        self,
        users: UserRepository,
        hasher: PasswordHasher,
        tokens: TokenService,
    ) -> None:
        self.users = users
        self.hasher = hasher
        self.tokens = tokens

    def execute(self, username: str, email: str, password: str, password2: str) -> AuthResult:
        if self.users.exists_by_username(username):
            raise FieldValidationError({"username": ["This username is already taken."]})
        if self.users.exists_by_email(email):
            raise FieldValidationError({"email": ["This email is already registered."]})
        if password != password2:
            raise FieldValidationError({"password2": ["Passwords do not match."]})

        nuevo_usuario = self.users.add(
            User(
                id=None,
                username=username,
                email=email,
                hashed_password=self.hasher.hash(password),
                date_joined=datetime.now(timezone.utc),
            )
        )

        return AuthResult(
            user=nuevo_usuario,
            access=self.tokens.create_access_token(nuevo_usuario),
            refresh=self.tokens.create_refresh_token(nuevo_usuario),
        )