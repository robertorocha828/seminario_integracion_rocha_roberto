# app/application/use_cases/emails/build_notification_recipients.py
from app.domain.entities.user import User
from app.domain.exceptions import PlainDetailError
from app.domain.repositories.user_repository import UserFilters, UserRepository

_SIN_LIMITE_DE_PAGINA = 1_000_000  # el envío masivo no pagina destinatarios


class BuildNotificationRecipientsUseCase:
    """Si se indica `user_id`, valida que sea un único destinatario elegible.
    Si no, construye la lista de todos los clientes activos con email."""

    def __init__(self, users: UserRepository) -> None:
        self.users = users

    def execute(self, user_id: int | None) -> list[User]:
        if user_id is not None:
            objetivo = self.users.get_by_id(user_id)
            if objetivo is None or not objetivo.is_active or objetivo.is_staff:
                raise PlainDetailError("Usuario no encontrado, inactivo o es staff.")
            return [objetivo]

        pagina = self.users.list(
            UserFilters(is_staff=False, is_active=True), page=1, page_size=_SIN_LIMITE_DE_PAGINA
        )
        return [u for u in pagina.items if u.email]