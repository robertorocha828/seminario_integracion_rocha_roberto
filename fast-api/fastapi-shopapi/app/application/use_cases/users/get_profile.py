# app/application/use_cases/users/get_profile.py
from app.application.use_cases.users.dtos import UserView
from app.domain.entities.user import User
from app.domain.repositories.order_repository import OrderRepository


class GetProfileUseCase:
    def __init__(self, orders: OrderRepository) -> None:
        self.orders = orders

    def execute(self, usuario: User) -> UserView:
        return UserView(usuario, self.orders.count_by_user(usuario.id))