# app/application/use_cases/orders/delete_order.py
from app.application.use_cases.orders.common import get_owned_order_or_404
from app.domain.entities.user import User
from app.domain.repositories.order_repository import OrderRepository


class DeleteOrderUseCase:
    def __init__(self, orders: OrderRepository) -> None:
        self.orders = orders

    def execute(self, order_id: int, current_user: User) -> None:
        order = get_owned_order_or_404(self.orders, order_id, current_user)
        self.orders.delete(order)