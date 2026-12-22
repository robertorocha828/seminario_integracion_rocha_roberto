# app/application/use_cases/auth/confirm_password_reset.py
from datetime import datetime, timezone

from app.domain.exceptions import FieldValidationError
from app.domain.repositories.password_reset_repository import PasswordResetRepository
from app.domain.repositories.user_repository import UserRepository
from app.domain.services.password_hasher import PasswordHasher
from app.domain.services.password_reset_tokens import decode_uid, hash_token


class ConfirmPasswordResetUseCase:
    def __init__(
        self,
        users: UserRepository,
        reset_tokens: PasswordResetRepository,
        hasher: PasswordHasher,
    ) -> None:
        self.users = users
        self.reset_tokens = reset_tokens
        self.hasher = hasher

    def execute(
        self, uid: str, token: str, new_password: str, new_password2: str
    ) -> dict[str, str]:
        if len(new_password) < 8:
            raise FieldValidationError(
                {"new_password": ["Ensure this field has at least 8 characters."]}
            )

        user_id = decode_uid(uid)
        usuario = self.users.get_by_id(user_id) if user_id is not None else None
        if usuario is None:
            raise FieldValidationError({"uid": ["Enlace inválido o expirado."]})

        ahora = datetime.now(timezone.utc)
        reset_token = self.reset_tokens.get_valid(usuario.id, hash_token(token), ahora)
        if reset_token is None:
            raise FieldValidationError({"token": ["Token inválido o expirado."]})

        if new_password != new_password2:
            raise FieldValidationError({"new_password2": ["Las contraseñas no coinciden."]})

        usuario.hashed_password = self.hasher.hash(new_password)
        self.users.update(usuario)

        reset_token.used_at = ahora
        self.reset_tokens.mark_used(reset_token)

        return {"detail": "Contraseña actualizada correctamente."}