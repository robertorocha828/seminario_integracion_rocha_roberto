# app/application/use_cases/orders/update_order_status.py
from app.domain.entities.order import ORDER_STATUS_CHOICES, Order
from app.domain.exceptions import NotFoundError, SimpleError
from app.domain.repositories.order_repository import OrderRepository


class UpdateOrderStatusUseCase:
    """Solo staff. No valida ownership ni transición de estados: un staff
    puede mover cualquier pedido a cualquier estado válido."""

    def __init__(self, orders: OrderRepository) -> None:
        self.orders = orders

    def execute(self, order_id: int, new_status: str) -> Order:
        order = self.orders.get_by_id(order_id)
        if order is None:
            raise NotFoundError("Not found.")

        if new_status not in ORDER_STATUS_CHOICES:
            raise SimpleError(f"Invalid status. Valid options: {ORDER_STATUS_CHOICES}")

        order.status = new_status
        return self.orders.update(order)