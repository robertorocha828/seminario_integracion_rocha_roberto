# app/application/use_cases/users/delete_user.py
from app.domain.exceptions import NotFoundError
from app.domain.repositories.user_repository import UserRepository


class DeleteUserUseCase:
    def __init__(self, users: UserRepository) -> None:
        self.users = users

    def execute(self, user_id: int) -> None:
        usuario = self.users.get_by_id(user_id)
        if usuario is None:
            raise NotFoundError("Not found.")
        self.users.delete(usuario)