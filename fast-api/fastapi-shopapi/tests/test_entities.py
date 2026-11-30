# tests/test_entities.py
from decimal import Decimal

from app.domain.entities.order import Order, OrderItem
from app.domain.entities.product import Product


def test_product_price_with_tax():
    product = Product(id=1, name="Teclado", price=Decimal("10.00"), category_id=1)
    assert product.price_with_tax == 11.5


def test_product_in_stock():
    assert Product(id=1, name="A", price=Decimal("1"), category_id=1, stock=0).in_stock is False
    assert Product(id=1, name="A", price=Decimal("1"), category_id=1, stock=5).in_stock is True


def test_order_recalculate_total_sums_items():
    order = Order(id=1, user_id=1)
    order.items = [
        OrderItem(id=1, order_id=1, product_id=1, quantity=2, unit_price=Decimal("10.00")),
        OrderItem(id=2, order_id=1, product_id=2, quantity=1, unit_price=Decimal("5.50")),
    ]
    order.recalculate_total()
    assert order.total == Decimal("25.50")
    assert order.num_items == 2


def test_order_find_item_by_product():
    order = Order(id=1, user_id=1)
    item = OrderItem(id=1, order_id=1, product_id=42, quantity=1, unit_price=Decimal("1"))
    order.items = [item]
    assert order.find_item_by_product(42) is item
    assert order.find_item_by_product(99) is None


def test_order_item_subtotal():
    item = OrderItem(id=1, order_id=1, product_id=1, quantity=3, unit_price=Decimal("4.00"))
    assert item.subtotal == 12.0