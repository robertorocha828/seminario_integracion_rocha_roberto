# app/application/use_cases/users/create_user.py
from datetime import datetime, timezone

from app.application.use_cases.users.dtos import UserView
from app.domain.entities.user import User
from app.domain.exceptions import PlainDetailError
from app.domain.repositories.order_repository import OrderRepository
from app.domain.repositories.user_repository import UserRepository
from app.domain.services.password_hasher import PasswordHasher


class CreateUserUseCase:
    def __init__(
        self, users: UserRepository, orders: OrderRepository, hasher: PasswordHasher
    ) -> None:
        self.users = users
        self.orders = orders
        self.hasher = hasher

    def execute(
        self,
        username: str,
        email: str,
        password: str,
        first_name: str,
        last_name: str,
        is_staff: bool,
        is_active: bool,
    ) -> UserView:
        if self.users.exists_by_username(username):
            raise PlainDetailError("This username is already taken.")
        if self.users.exists_by_email(email):
            raise PlainDetailError("This email is already registered.")

        creado = self.users.add(
            User(
                id=None,
                username=username,
                email=email,
                hashed_password=self.hasher.hash(password),
                first_name=first_name,
                last_name=last_name,
                is_staff=is_staff,
                is_active=is_active,
                date_joined=datetime.now(timezone.utc),
            )
        )
        return UserView(creado, self.orders.count_by_user(creado.id))