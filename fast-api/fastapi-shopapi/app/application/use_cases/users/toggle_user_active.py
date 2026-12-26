# app/application/use_cases/users/toggle_user_active.py
from app.domain.exceptions import NotFoundError
from app.domain.repositories.user_repository import UserRepository


class ToggleUserActiveUseCase:
    def __init__(self, users: UserRepository) -> None:
        self.users = users

    def execute(self, user_id: int) -> tuple[str, bool]:
        usuario = self.users.get_by_id(user_id)
        if usuario is None:
            raise NotFoundError("Not found.")

        usuario.is_active = not usuario.is_active
        actualizado = self.users.update(usuario)
        estado = "activated" if actualizado.is_active else "deactivated"
        return f"User {estado}.", actualizado.is_active