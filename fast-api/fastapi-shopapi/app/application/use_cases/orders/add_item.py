# app/application/use_cases/orders/add_item.py
from app.application.use_cases.orders.common import get_owned_order_or_404
from app.domain.entities.order import Order, OrderItem
from app.domain.entities.user import User
from app.domain.exceptions import FieldValidationError, SimpleError
from app.domain.repositories.order_repository import OrderRepository
from app.domain.repositories.product_repository import ProductRepository


class AddItemUseCase:
    def __init__(self, orders: OrderRepository, products: ProductRepository) -> None:
        self.orders = orders
        self.products = products

    def execute(self, order_id: int, current_user: User, product_id: int, quantity: int) -> Order:
        order = get_owned_order_or_404(self.orders, order_id, current_user)

        if order.status != "pending":
            raise SimpleError(f'Cannot modify an order with status "{order.status}".')

        producto = self.products.get_by_id(product_id)
        if producto is None or not producto.is_active:
            raise FieldValidationError(
                {"product_id": [f"Product {product_id} not found or inactive."]}
            )
        if producto.stock < quantity:
            raise FieldValidationError(
                {"non_field_errors": [f"Insufficient stock: only {producto.stock} units available."]}
            )

        item_existente = order.find_item_by_product(producto.id)
        if item_existente is not None:
            item_existente.quantity += quantity
        else:
            order.items.append(
                OrderItem(
                    id=None,
                    order_id=order.id,
                    product_id=producto.id,
                    quantity=quantity,
                    unit_price=producto.price,
                )
            )
        producto.stock -= quantity
        self.products.update(producto)

        order.recalculate_total()
        return self.orders.update(order)