# app/application/use_cases/orders/create_order.py
from app.domain.entities.order import Order
from app.domain.repositories.order_repository import OrderRepository


class CreateOrderUseCase:
    def __init__(self, orders: OrderRepository) -> None:
        self.orders = orders

    def execute(self, user_id: int) -> Order:
        return self.orders.add(Order(id=None, user_id=user_id, status="pending"))