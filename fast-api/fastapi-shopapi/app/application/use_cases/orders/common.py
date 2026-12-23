# app/application/use_cases/orders/common.py
from app.domain.entities.order import Order
from app.domain.entities.user import User
from app.domain.exceptions import NotFoundError
from app.domain.repositories.order_repository import OrderRepository


def get_owned_order_or_404(orders: OrderRepository, order_id: int, current_user: User) -> Order:
    """Staff puede ver cualquier pedido; un cliente solo los suyos — si no es
    el dueño, se oculta como 404 en vez de 403 (no revela que el pedido existe)."""
    order = orders.get_by_id(order_id)
    if order is not None and not current_user.is_staff and order.user_id != current_user.id:
        order = None
    if order is None:
        raise NotFoundError("Not found.")
    return order