# app/application/use_cases/users/list_users.py
from app.application.use_cases.users.dtos import UserView
from app.domain.repositories.order_repository import OrderRepository
from app.domain.repositories.user_repository import UserFilters, UserRepository
from app.domain.value_objects import Page


class ListUsersUseCase:
    def __init__(self, users: UserRepository, orders: OrderRepository) -> None:
        self.users = users
        self.orders = orders

    def execute(self, filters: UserFilters, page: int, page_size: int) -> Page[UserView]:
        pagina = self.users.list(filters, page, page_size)
        vistas = [UserView(u, self.orders.count_by_user(u.id)) for u in pagina.items]
        return Page(items=vistas, total=pagina.total, page=page, page_size=page_size)