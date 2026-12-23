# app/application/use_cases/orders/confirm_order.py
from app.application.use_cases.orders.common import get_owned_order_or_404
from app.domain.entities.order import Order
from app.domain.entities.user import User
from app.domain.exceptions import SimpleError
from app.domain.repositories.order_repository import OrderRepository


class ConfirmOrderUseCase:
    def __init__(self, orders: OrderRepository) -> None:
        self.orders = orders

    def execute(self, order_id: int, current_user: User) -> Order:
        order = get_owned_order_or_404(self.orders, order_id, current_user)

        if order.status != "pending":
            raise SimpleError("Only pending orders can be confirmed.")
        if not order.items:
            raise SimpleError("Cannot confirm an order with no items.")

        order.status = "confirmed"
        return self.orders.update(order)