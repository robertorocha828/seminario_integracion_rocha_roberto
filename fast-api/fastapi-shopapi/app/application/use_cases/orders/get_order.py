# app/application/use_cases/orders/get_order.py
from app.application.use_cases.orders.common import get_owned_order_or_404
from app.domain.entities.order import Order
from app.domain.entities.user import User
from app.domain.repositories.order_repository import OrderRepository


class GetOrderUseCase:
    def __init__(self, orders: OrderRepository) -> None:
        self.orders = orders

    def execute(self, order_id: int, current_user: User) -> Order:
        return get_owned_order_or_404(self.orders, order_id, current_user)