# app/application/use_cases/users/get_user.py
from app.application.use_cases.users.dtos import UserView
from app.domain.exceptions import NotFoundError
from app.domain.repositories.order_repository import OrderRepository
from app.domain.repositories.user_repository import UserRepository


class GetUserUseCase:
    def __init__(self, users: UserRepository, orders: OrderRepository) -> None:
        self.users = users
        self.orders = orders

    def execute(self, user_id: int) -> UserView:
        usuario = self.users.get_by_id(user_id)
        if usuario is None:
            raise NotFoundError("Not found.")
        return UserView(usuario, self.orders.count_by_user(user_id))