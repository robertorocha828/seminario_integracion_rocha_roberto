# app/application/use_cases/orders/list_orders.py
from app.domain.entities.order import Order
from app.domain.entities.user import User
from app.domain.repositories.order_repository import OrderFilters, OrderRepository
from app.domain.value_objects import Page


class ListOrdersUseCase:
    def __init__(self, orders: OrderRepository) -> None:
        self.orders = orders

    def execute(
        self, current_user: User, filters: OrderFilters, page: int, page_size: int
    ) -> Page[Order]:
        if not current_user.is_staff:
            filters.user_id = current_user.id
        return self.orders.list(filters, page, page_size)