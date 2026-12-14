# app/application/use_cases/auth/request_password_reset.py
import logging

from app.domain.repositories.password_reset_repository import PasswordResetRepository
from app.domain.repositories.user_repository import UserRepository
from app.domain.services.password_reset_tokens import encode_uid, generate_reset_token, new_expiry
from app.domain.entities.password_reset_token import PasswordResetToken

logger = logging.getLogger(__name__)

_MENSAJE_GENERICO = "Si el correo está registrado, recibirás un enlace de recuperación."


class RequestPasswordResetUseCase:
    """No revela si el email existe: siempre responde con el mismo mensaje."""

    def __init__(
        self,
        users: UserRepository,
        reset_tokens: PasswordResetRepository,
        frontend_url: str,
        debug: bool,
    ) -> None:
        self.users = users
        self.reset_tokens = reset_tokens
        self.frontend_url = frontend_url
        self.debug = debug

    def execute(self, email: str) -> dict[str, str]:
        usuario = self.users.get_by_email(email)
        reset_link_dev_only: str | None = None

        if usuario is not None and usuario.is_active:
            token_plano, token_hash = generate_reset_token()
            self.reset_tokens.add(
                PasswordResetToken(
                    id=None,
                    user_id=usuario.id,
                    token_hash=token_hash,
                    expires_at=new_expiry(),
                )
            )

            uid = encode_uid(usuario.id)
            reset_link = f"{self.frontend_url}/password-reset/confirm/?uid={uid}&token={token_plano}"
            logger.info("Enlace de recuperación para %s: %s", usuario.email, reset_link)

            if self.debug:
                reset_link_dev_only = reset_link

        body = {"detail": _MENSAJE_GENERICO}
        if reset_link_dev_only:
            body["reset_link_dev_only"] = reset_link_dev_only
        return body