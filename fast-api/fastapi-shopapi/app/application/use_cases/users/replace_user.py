# app/application/use_cases/users/replace_user.py
from app.application.use_cases.users.dtos import UserView
from app.domain.exceptions import NotFoundError, PlainDetailError
from app.domain.repositories.order_repository import OrderRepository
from app.domain.repositories.user_repository import UserRepository


class ReplaceUserUseCase:
    def __init__(self, users: UserRepository, orders: OrderRepository) -> None:
        self.users = users
        self.orders = orders

    def execute(
        self,
        user_id: int,
        email: str,
        first_name: str,
        last_name: str,
        is_staff: bool,
        is_active: bool,
    ) -> UserView:
        usuario = self.users.get_by_id(user_id)
        if usuario is None:
            raise NotFoundError("Not found.")

        if self.users.exists_by_email(email, exclude_id=user_id):
            raise PlainDetailError("This email is already in use.")

        usuario.email = email
        usuario.first_name = first_name
        usuario.last_name = last_name
        usuario.is_staff = is_staff
        usuario.is_active = is_active

        actualizado = self.users.update(usuario)
        return UserView(actualizado, self.orders.count_by_user(user_id))