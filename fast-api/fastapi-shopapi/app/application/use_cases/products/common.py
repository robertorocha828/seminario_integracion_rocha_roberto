# app/application/use_cases/products/common.py
from decimal import Decimal

from app.application.use_cases.products.dtos import ProductView
from app.domain.entities.category import Category
from app.domain.exceptions import FieldValidationError, PlainDetailError
from app.domain.repositories.category_repository import CategoryRepository
from app.domain.repositories.product_repository import ProductRepository


def validar_precio_stock(price: Decimal | None, stock: int | None) -> None:
    if price is not None and price <= 0:
        raise FieldValidationError({"price": ["Price must be greater than 0."]})
    if stock is not None and stock < 0:
        raise FieldValidationError({"stock": ["Stock cannot be negative."]})


def obtener_categoria_activa(categories: CategoryRepository, category_id: int) -> Category:
    categoria = categories.get_by_id(category_id)
    if categoria is None or not categoria.is_active:
        raise PlainDetailError("Invalid category_id: category does not exist or is not active.")
    return categoria


def to_view(product, products: ProductRepository) -> ProductView:
    total = products.count_active_by_category(product.category_id) if product.category else 0
    return ProductView(product=product, category_total_products=total)