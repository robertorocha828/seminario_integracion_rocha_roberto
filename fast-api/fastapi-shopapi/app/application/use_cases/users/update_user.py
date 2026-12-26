# app/application/use_cases/users/update_user.py
from typing import Any

from app.application.use_cases.users.dtos import UserView
from app.domain.exceptions import NotFoundError, PlainDetailError
from app.domain.repositories.order_repository import OrderRepository
from app.domain.repositories.user_repository import UserRepository


class UpdateUserUseCase:
    def __init__(self, users: UserRepository, orders: OrderRepository) -> None:
        self.users = users
        self.orders = orders

    def execute(self, user_id: int, changes: dict[str, Any]) -> UserView:
        usuario = self.users.get_by_id(user_id)
        if usuario is None:
            raise NotFoundError("Not found.")

        if "email" in changes and self.users.exists_by_email(changes["email"], exclude_id=user_id):
            raise PlainDetailError("This email is already in use.")

        for campo, valor in changes.items():
            setattr(usuario, campo, valor)

        actualizado = self.users.update(usuario)
        return UserView(actualizado, self.orders.count_by_user(user_id))